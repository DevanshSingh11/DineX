"""Regression checks for allergy filtering, optional Groq, and the bundled first restaurant."""

from dataclasses import replace
from pathlib import Path

import httpx
import json
import pytest
from sqlalchemy import select

from dinex import groq
from dinex.assistant import answer
from dinex.catalog import menu
from dinex.config import Config
from dinex.db import make_engine, migrate, unit
from dinex.demo import install_demo
from dinex.models import Category, DiningTable, Item, Restaurant, Staff
from .conftest import ok


CFG = Config(Path("unused"), "x" * 48)


def recipe(id_, name, **updates):
    return dict(
        {
            "id": id_,
            "name": name,
            "available": True,
            "featured": False,
            "price": 12000,
            "category_id": 9,
            "dietary": "vegan",
            "description": "",
            "ingredients": "Rice, lime",
            "recipe_status": "reviewed",
            "allergens": [],
            "may_contain": [],
            "groups": [],
        },
        **updates,
    )


def test_allergy_confirmation_excludes_traces_options_and_missing_records():
    items = [
        recipe(1, "Lime ice"),
        recipe(2, "Peanut ice", allergens=["peanut"]),
        recipe(3, "Vanilla ice", may_contain=["peanut"]),
        recipe(4, "Old recipe", recipe_status="unreviewed"),
        recipe(5, "House scoop", groups=[{"options": [{"name": "Peanut crumble"}]}]),
        recipe(6, "Egg custard", ingredients="Egg, sugar"),
        recipe(7, "Sold out", available=False),
        recipe(8, "Undocumented", ingredients=""),
    ]
    menu_ = {"items": items, "categories": [{"id": 9, "name": "Desserts"}]}
    q = "I have a peanut allergy and can't eat eggs. Show me desserts."
    first = answer(CFG, q, menu_)
    assert (
        first["needs_confirmation"]
        and not first["items"]
        and set(first["avoid"]) == {"peanut", "egg"}
    )
    assert not answer(CFG, q, menu_, ["peanut"], confirmed=True)["items"]
    final = answer(CFG, q, menu_, first["avoid"], confirmed=True)
    assert [i["id"] for i in final["items"]] == [1] and final["ask_staff"]
    assert answer(CFG, "I'm allergic to kiwi and peanuts.", menu_, ["peanut"], True)[
        "unresolved"
    ]
    assert answer(CFG, "What can I eat with a kiwi allergy?", menu_)["items"] == []
    assert (
        answer(
            CFG,
            "I'm allergic to peanuts. Can I have Peanut ice?",
            menu_,
            ["peanut"],
            True,
        )["items"]
        == []
    )


@pytest.mark.parametrize(
    "phrase",
    [
        "i hace allergy from penuts",
        "I have an alergy from peanuts",
        "I'm allergic to penuts",
        "I have a penut allergy",
        "Mujhe moongphali se allergy hai",
        "I have allergy from penuts tell me what can I eat",
    ],
)
def test_spoken_allergy_matches_manual_filter(phrase, monkeypatch):
    def unexpected(*args):
        pytest.fail("A recognized allergy can use the restaurant's local records")

    monkeypatch.setattr(groq, "interpret", unexpected)
    cfg = replace(CFG, groq_key="unused-test-key")
    catalog = {
        "items": [
            recipe(1, "Lime ice"),
            recipe(2, "Peanut rice", allergens=["peanut"]),
            recipe(3, "Ice cream", may_contain=["peanut"]),
            recipe(4, "Salad", groups=[{"options": [{"name": "Groundnut dressing"}]}]),
            recipe(5, "House stew", recipe_status="unreviewed"),
        ]
    }
    first = answer(cfg, phrase, catalog)
    assert (
        first["needs_confirmation"]
        and first["avoid"] == ["peanut"]
        and not first["items"]
    )
    result = answer(cfg, phrase, catalog, first["avoid"], True)
    manual = answer(cfg, "Show me dishes", catalog, ["peanut"], True)
    assert result["items"] == manual["items"] and [
        r["id"] for r in result["items"]
    ] == [1]
    assert not result["unresolved"]


def test_misspelled_peanut_with_another_unknown_restriction():
    catalog = {"items": [recipe(1, "Lime ice")]}
    for confirmed in (False, True):
        result = answer(
            CFG, "i hace allergy from penuts and kiwi", catalog, ["peanut"], confirmed
        )
        assert result["unresolved"] and result["ask_staff"] and not result["items"]


def test_seed_survives_restart_and_searches_entire_menu(tmp_path):
    engine = make_engine(tmp_path / "demo.sqlite3")
    migrate(engine)
    assert "128 dishes" in install_demo(engine, only_if_empty=True)
    with unit(engine, True) as db:
        r = db.scalars(select(Restaurant)).one()
        assert (r.slug, r.status, r.currency) == ("saffron-courtyard", "active", "INR")
        catalog = menu(db, r.id, True)
        assert len(catalog["items"]) == 128 and len(catalog["categories"]) == 16
        assert len(db.scalars(select(DiningTable)).all()) == 8
        desserts = answer(
            CFG, "मुझे मूंगफली से एलर्जी है। मिठाई दिखाओ।", catalog, ["peanut"], True
        )
        assert desserts["items"] and all(
            "peanut" not in i["may_contain"] + i["allergens"] for i in desserts["items"]
        )
        assert any(
            i["name"] == "Iced Badam Milk"
            for i in answer(CFG, "What goes into Iced Badam Milk?", catalog)["items"]
        )
        indian = answer(
            CFG, "I'm allergic to peanuts. Show me desserts.", catalog, ["peanut"], True
        )
        assert {i["id"] for i in desserts["items"]} == {
            i["id"] for i in indian["items"]
        }
        all_food = answer(CFG, "I'm allergic to peanuts.", catalog, ["peanut"], True)
        assert len(all_food["items"]) > 50
        assert all(
            i["price"] < 16500
            for i in answer(CFG, "vegan desserts under ₹165", catalog)["items"]
        )
        db.scalars(select(Staff)).one().name = "Changed owner"
        first = db.scalars(select(Item).order_by(Item.id)).first()
        first.available = False
    install_demo(engine)
    with unit(engine) as db:
        assert db.scalars(select(Staff)).one().name == "Changed owner"
        assert not db.scalars(select(Item).order_by(Item.id)).first().available
    engine.dispose()


def test_v1_migration_preserves_items_and_marks_records_unreviewed(world, dining):
    r, stock, _ = dining
    engine = world.app.state.engine
    with engine.begin() as con:
        for column in ("recipe_status", "allergens", "may_contain"):
            con.exec_driver_sql(f"ALTER TABLE items DROP COLUMN {column}")
        con.exec_driver_sql("PRAGMA user_version=1")
    migrate(engine)
    migrate(engine)
    with unit(engine) as db:
        item = db.get(Item, stock.dish["id"])
        assert item.name == stock.dish["name"] and item.price == stock.spec["price"]
        assert (
            item.recipe_status == "unreviewed"
            and item.allergens == []
            and item.may_contain == []
        )
        assert db.get(Category, item.category_id).tenant == r.id


def test_groq_interpretation_keeps_catalog_facts_and_original_budget(monkeypatch):
    cfg = replace(CFG, groq_key="test-chat-key")
    catalog = {
        "items": [recipe(1, "Lime ice"), recipe(2, "Expensive", price=41000)],
        "categories": [{"id": 9, "name": "Desserts"}],
    }

    def respond(request):
        assert str(request.url) == "https://api.groq.com/openai/v1/chat/completions"
        assert request.headers["authorization"] == "Bearer test-chat-key"
        payload = json.loads(request.content)
        assert payload["model"] == "openai/gpt-oss-20b"
        response_format = payload["response_format"]
        assert response_format["type"] == "json_schema"
        contract = response_format["json_schema"]
        assert (
            contract["strict"] is True
            and contract["schema"]["additionalProperties"] is False
        )
        assert set(contract["schema"]["required"]) == {
            "search",
            "restriction",
            "avoid",
            "needs_staff",
        }
        assert json.loads(payload["messages"][1]["content"]) == {
            "request": "Desserts under ₹150",
            "menu_categories": ["Desserts"],
        }
        assert cfg.groq_key.encode() not in request.content
        reply = {
            "search": "desserts",
            "restriction": False,
            "avoid": [],
            "needs_staff": False,
            "price": 1,
        }
        return httpx.Response(
            200,
            json={
                "choices": [
                    {"finish_reason": "stop", "message": {"content": json.dumps(reply)}}
                ]
            },
        )

    with httpx.Client(transport=httpx.MockTransport(respond)) as client:
        monkeypatch.setattr(httpx, "post", client.post)
        result = answer(cfg, "Desserts under ₹150", catalog)
    assert result["mode"] == "Groq"
    assert [(row["id"], row["price"]) for row in result["items"]] == [(1, 12000)]

    def offline(*args, **kwargs):
        raise httpx.ConnectError("offline")

    monkeypatch.setattr(httpx, "post", offline)
    local = answer(cfg, "Lime ice", catalog)
    assert "unavailable" in local["mode"] and local["items"][0]["id"] == 1


def test_audio_is_visit_and_plan_scoped_and_never_orders(world, dining, monkeypatch):
    r, _, guest = dining
    path = "/api/guest/assistant/transcribe"
    headers = {"Content-Type": "audio/wav"}
    assert world.http().post(path, content=b"clip", headers=headers).status_code == 401
    assert guest.post(path, content=b"clip", headers=headers).status_code == 503
    world.app.state.cfg = replace(world.app.state.cfg, groq_key="only-on-server")

    def fake(cfg, clip, mime):
        assert clip == b"clip" and mime == "audio/wav"
        return "I am allergic to peanuts."

    monkeypatch.setattr(groq, "transcribe", fake)
    assert ok(guest.post(path, content=b"clip", headers=headers)) == {
        "transcript": "I am allergic to peanuts."
    }
    assert (
        guest.post(
            path, content=b"clip", headers={"Content-Type": "text/plain"}
        ).status_code
        == 415
    )
    assert (
        guest.post(
            path, content=b"x" * (groq.AUDIO_LIMIT + 1), headers=headers
        ).status_code
        == 413
    )
    guest_menu = guest.get("/api/guest/menu")
    assert ok(guest_menu)["guide"]["groq"]
    assert "only-on-server" not in guest_menu.text
    assert (
        guest.post(
            path, content=b"raw AAC", headers={"Content-Type": "audio/aac"}
        ).status_code
        == 415
    )
    assert ok(guest.get("/api/guest/state"))["orders"] == []
    p = world.platform()
    plan = ok(
        p.post("/api/platform/plans", json={"name": "No voices", "assistant": False})
    )
    ok(p.put(f"/api/platform/restaurants/{r.id}/plan", json={"plan_id": plan["id"]}))
    assert guest.post(path, content=b"clip", headers=headers).status_code == 403
    assert not ok(guest.get("/api/guest/menu"))["guide"]["enabled"]


def test_new_ingredient_question_reaches_staff_while_previous_one_is_open(dining):
    restaurant, _, guest = dining
    endpoint = "/api/guest/services"
    old = ok(
        guest.post(
            endpoint, json={"kind": "assistance", "note": "Please bring a chair."}
        )
    )
    first = {
        "kind": "ingredient_check",
        "note": "Please check the fryer for peanut traces.",
    }
    second = {"kind": "ingredient_check", "note": "Also check the sauce for sesame."}
    first_id = ok(guest.post(endpoint, json=first))["id"]
    assert ok(guest.post(endpoint, json=first))["id"] == first_id
    second_id = ok(guest.post(endpoint, json=second))["id"]
    assert len({old["id"], first_id, second_id}) == 3
    queue = ok(restaurant.c.get("/api/restaurant/services"))
    assert {r["note"] for r in queue if r["kind"] == "ingredient_check"} == {
        first["note"],
        second["note"],
    }


def test_groq_audio_multipart_and_editable_transcript(monkeypatch):
    from email import policy
    from email.parser import BytesParser

    cfg = replace(
        CFG,
        groq_key="test-audio-key",
        groq_transcription_model="whisper-large-v3-turbo",
    )
    audio = b"short test recording"
    response_text = "  मुझे बिना दूध की चाय चाहिए।  "

    def respond(request):
        assert str(request.url) == "https://api.groq.com/openai/v1/audio/transcriptions"
        assert request.headers["authorization"] == "Bearer test-audio-key"
        content_type = request.headers["content-type"]
        assert content_type.startswith("multipart/form-data;")
        mime = BytesParser(policy=policy.default).parsebytes(
            f"Content-Type: {content_type}\r\n\r\n".encode() + request.content
        )
        parts = {
            p.get_param("name", header="content-disposition"): p
            for p in mime.iter_parts()
        }
        assert set(parts) == {"file", "model", "response_format"}
        assert parts["file"].get_filename() == "voice-note.m4a"
        assert parts["file"].get_content_type() == "audio/m4a"
        assert parts["file"].get_payload(decode=True) == audio
        assert parts["model"].get_content() == cfg.groq_transcription_model
        assert parts["response_format"].get_content() == "json"
        return httpx.Response(200, json={"text": response_text})

    with httpx.Client(transport=httpx.MockTransport(respond)) as client:
        monkeypatch.setattr(httpx, "post", client.post)
        assert groq.transcribe(cfg, audio, "audio/m4a") == response_text.strip()
        for response_text in (" ", "a" * 401):
            assert groq.transcribe(cfg, audio, "audio/m4a") == ""


def test_configured_groq_chat_model_uses_validated_json(monkeypatch):
    cfg = replace(CFG, groq_key="test", groq_model="llama-3.3-70b-versatile")
    reply = {
        "search": "dessert",
        "restriction": True,
        "avoid": ["milk"],
        "needs_staff": False,
    }

    def respond(request):
        data = json.loads(request.content)
        assert data["model"] == cfg.groq_model
        assert data["response_format"] == {"type": "json_object"}
        assert (
            "JSON" in data["messages"][0]["content"]
            and "needs_staff" in data["messages"][0]["content"]
        )
        return httpx.Response(
            200,
            json={
                "choices": [
                    {"finish_reason": "stop", "message": {"content": json.dumps(reply)}}
                ]
            },
        )

    with httpx.Client(transport=httpx.MockTransport(respond)) as client:
        monkeypatch.setattr(httpx, "post", client.post)
        result = answer(cfg, "Find dessert", {"items": [recipe(1, "House ice")]})
        assert (
            result["mode"] == "Groq"
            and result["needs_confirmation"]
            and result["items"] == []
        )
        reply["avoid"] = ["undocumented"]
        with pytest.raises(ValueError, match="Invalid menu interpretation"):
            groq.interpret(cfg, "Find dessert", ["Desserts"])


def test_malformed_groq_response_and_rate_limit_fall_back(monkeypatch):
    cfg = replace(CFG, groq_key="test-key")
    catalog = {"items": [recipe(1, "Lime ice")]}
    responses = [
        httpx.Response(429),
        httpx.Response(
            200,
            json={
                "choices": [{"finish_reason": "length", "message": {"content": "{}"}}]
            },
        ),
        httpx.Response(
            200,
            json={
                "choices": [
                    {"finish_reason": "stop", "message": {"content": "invalid"}}
                ]
            },
        ),
        httpx.Response(
            200,
            json={
                "choices": [
                    {
                        "finish_reason": "stop",
                        "message": {
                            "content": '{"search":"ice","avoid":["unknown"],"needs_staff":false,"restriction":false}'
                        },
                    }
                ]
            },
        ),
    ]
    with httpx.Client(
        transport=httpx.MockTransport(lambda request: responses.pop(0))
    ) as client:
        monkeypatch.setattr(httpx, "post", client.post)
        while responses:
            result = answer(cfg, "Lime ice", catalog)
            assert "unavailable" in result["mode"] and [
                r["id"] for r in result["items"]
            ] == [1]


def test_old_env_and_groq_key_setup(tmp_path, monkeypatch, capsys):
    import sys
    from dotenv import dotenv_values
    from dinex import __main__ as cli, config

    monkeypatch.setattr(config, "ROOT", tmp_path)
    monkeypatch.setattr(cli, "ROOT", tmp_path)
    for name in ("GROQ_API_KEY", "DINEX_GROQ_MODEL", "DINEX_GROQ_TRANSCRIPTION_MODEL"):
        monkeypatch.delenv(name, raising=False)
    path = tmp_path / ".env"
    previous = (
        "DINEX_SECRET="
        + "s" * 48
        + "\nGEMINI_API_KEY=old-google-key\nDINEX_GEMINI_MODEL=old/model\n"
    )
    path.write_text(previous)
    assert config.load_config().groq_key == ""
    monkeypatch.setattr(sys, "argv", ["dinex", "set-groq"])
    monkeypatch.setattr(cli, "getpass", lambda _: "AIzaExampleOldGoogleKey")

    def unexpected(*args, **kwargs):
        pytest.fail("Legacy key was sent to a provider")

    monkeypatch.setattr(groq, "interpret", unexpected)
    with pytest.raises(SystemExit, match="Google API key"):
        cli.main()
    assert path.read_text() == previous

    def sample(cfg, question, categories):
        assert cfg.groq_key == "test-new-groq-key"
        assert (
            cfg.groq_model == "openai/gpt-oss-20b"
            and cfg.groq_transcription_model == "whisper-large-v3"
        )
        assert categories == ["Rice"]

    monkeypatch.setattr(cli, "getpass", lambda _: "test-new-groq-key")
    monkeypatch.setattr(groq, "interpret", sample)
    cli.main()
    saved = path.read_bytes()
    assert config.load_config().groq_key == "test-new-groq-key"
    assert dotenv_values(path)["DINEX_SECRET"] == "s" * 48
    assert "test-new-groq-key" not in capsys.readouterr().out

    def denied(*args, **kwargs):
        response = httpx.Response(
            401, request=httpx.Request("POST", groq.API_ROOT + "/chat/completions")
        )
        response.raise_for_status()

    monkeypatch.setattr(cli, "getpass", lambda _: "unaccepted-key")
    monkeypatch.setattr(groq, "interpret", denied)
    with pytest.raises(SystemExit, match="HTTP 401"):
        cli.main()
    assert path.read_bytes() == saved


def test_followups_use_live_recipes_original_positions_and_limits():
    catalog = {
        "categories": [{"id": 9, "name": "Desserts"}],
        "items": [
            recipe(
                1,
                "Mango ice",
                ingredients="Mango, lime",
                price=14000,
                minutes=8,
                featured=True,
            ),
            recipe(
                2, "Berry ice", ingredients="Berries, mint", price=11000, minutes=12
            ),
            recipe(3, "Apple ice", price=9000, minutes=0),
            recipe(4, "Vanilla ice", price=25000, minutes=2),
        ],
    }
    assert (
        answer(CFG, "Desserts under ₹1,00,000.50", catalog)["limits"]["price_ceiling"]
        == 10000049
    )
    first = answer(CFG, "Vegan desserts under ₹150", catalog)
    ids = [row["id"] for row in first["items"]]
    assert ids == [1, 3, 2]
    context = {"item_ids": ids, "limits": first["limits"]}

    def ask(text, avoid=()):
        return answer(CFG, text, catalog, avoid, context=context)

    assert [r["id"] for r in ask("Cheapest of these")["items"]] == [3, 2, 1]
    assert [r["id"] for r in ask("Which of those is quickest?")["items"]] == [1, 2]
    assert [
        r["id"] for r in ask("Which of those is cheapest with mango?")["items"]
    ] == [1]
    assert [r["id"] for r in ask("Compare the first two")["items"]] == [1, 3]
    assert [r["id"] for r in ask("Only those under ₹120")["items"]] == [3, 2]
    assert ask("What’s in that one?")["items"] == []
    assert [r["id"] for r in ask("What goes into the second one?")["items"]] == [3]
    catalog["items"][2]["available"] = False
    assert not ask("What goes into the second one?")["items"]
    catalog["items"][1]["price"] = 15000
    assert [r["id"] for r in ask("Cheapest of these")["items"]] == [1]
    # A fresh topic searches the whole menu, including dishes outside the previous budget.
    assert [r["id"] for r in ask("What goes into Vanilla ice?")["items"]] == [4]


def test_followup_rechecks_allergens_and_reports_recorded_traces():
    catalog = {
        "categories": [{"id": 9, "name": "Desserts"}],
        "items": [
            recipe(1, "Fruit cup", may_contain=["peanut"], minutes=6),
            recipe(2, "Lime ice", ingredients="Lime, sugar", minutes=9),
        ],
    }
    first = answer(CFG, "desserts", catalog)
    context = {"item_ids": [1, 2], "limits": first["limits"]}
    a = answer(CFG, "Does the first one contain peanuts?", catalog, context=context)
    assert "possible trace" in a["message"] and a["ask_staff"] and not a["unresolved"]
    a = answer(CFG, "Cheapest of these", catalog, ["peanut"], context=context)
    assert [r["id"] for r in a["items"]] == [2] and a["preparation_note"]
    a = answer(CFG, "Desserts under 9 minutes", catalog)
    assert [r["id"] for r in a["items"]] == [1] and a["limits"]["price_ceiling"] is None
    assert not answer(CFG, "Compare the first two", catalog)["items"]
