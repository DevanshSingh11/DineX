import { h, actions, button, field, wordmark } from "./ui.js";

const fileTypes = {
  m4a: "audio/m4a",
  mp4: "audio/mp4",
  wav: "audio/wav",
  mp3: "audio/mpeg",
  ogg: "audio/ogg",
  flac: "audio/flac",
  mpeg: "audio/mpeg",
  mpga: "audio/mpga",
  webm: "audio/webm",
};

export function createGuide({
  catalog,
  call,
  cash,
  onDish,
  onStaff,
  canOrder,
}) {
  const names = Object.fromEntries(
    catalog.allergen_options.map(({ id, name }) => [id, name]),
  );
  const featured =
    catalog.items.find((i) => i.available && i.featured) ||
    catalog.items.find((i) => i.available);
  const examples = [
    ["Find a starter", "Show me vegetarian starters"],
    [
      "Check ingredients",
      featured
        ? "What goes into " + featured.name + "?"
        : "Compare the ingredients in two dishes",
    ],
    ["Avoid peanuts", "I’m allergic to peanuts. What can I choose?"],
  ];
  const turns = [];
  let context = null;
  const format = (codes) => codes.map((id) => names[id] || id).join(", ");
  let draft = "",
    language = "en-IN",
    selected = new Set(),
    last = null,
    shown = 4;
  let activeMic = null,
    generation = 0,
    unresolvedRequest = "";
  function leave() {
    generation++;
    if (activeMic) {
      const mic = activeMic;
      activeMic = null;
      mic.abort();
    }
    window.speechSynthesis?.cancel();
  }

  function pane() {
    leave();
    const generationHere = generation;
    const live = () => generation === generationHere;
    const status = h("p", { class: "ai-status", role: "status" });
    const results = h("section", {
      class: "ai-results",
      "aria-label": "Menu matches",
    });
    const input = h("textarea", {
      name: "question",
      id: "ai-question",
      rows: 2,
      maxlength: 400,
      placeholder: "What sounds good, or what do you need to avoid?",
      value: draft,
    });
    const trail = h("details", { class: "ai-history" });
    const suggestions = h("div", {
      class: "ai-examples",
      "aria-label": "Example questions",
    });
    const submit = h("button", { class: "btn", type: "submit" }, "Find dishes");
    const filterCount = h("summary", {});
    const filterPanel = h("details", { class: "ai-filters" }, filterCount);
    const checks = new Map();
    let busy = false;
    function syncFilters() {
      for (const [id, box] of checks) box.checked = selected.has(id);
      filterCount.textContent = selected.size
        ? "Allergy filters · " + format([...selected])
        : "Add allergy filters";
      if (unresolvedRequest)
        filterCount.textContent = "An ingredient needs a kitchen check";
    }
    function updateDraft(value) {
      draft = value;
      input.value = value;
    }
    input.addEventListener("input", () => updateDraft(input.value));
    const filterGrid = h("div", { class: "ai-filter-grid" });
    for (const { id, name } of catalog.allergen_options) {
      const box = h("input", { type: "checkbox" });
      checks.set(id, box);
      box.addEventListener("change", () => {
        if (box.checked) selected.add(id);
        else selected.delete(id);
        if (!last?.answer.needs_confirmation) last = null;
        syncFilters();
        draw();
      });
      filterGrid.append(h("label", { class: "check" }, box, name));
    }
    filterPanel.append(
      filterGrid,
      button(
        "Clear filters",
        () => {
          selected.clear();
          last = null;
          unresolvedRequest = "";
          context = null;
          turns.length = 0;
          syncFilters();
          draw();
        },
        "btn quiet small",
      ),
    );
    syncFilters();

    async function find(confirmed, supplied = "") {
      const question =
        supplied ||
        input.value.trim() ||
        (selected.size ? "Show me dishes" : "");
      if (!question || busy) return;
      if (last?.answer.needs_confirmation && !confirmed) {
        status.textContent =
          "Confirm the allergy filters below, or clear them before starting a different request.";
        return;
      }
      if (unresolvedRequest) {
        status.textContent =
          "Your earlier ingredient request still needs staff confirmation. Clear filters to start a new search.";
        draw();
        return;
      }
      busy = true;
      results.setAttribute("aria-busy", "true");
      results.replaceChildren();
      submit.disabled = true;
      input.readOnly = true;
      const askedWith = [...selected];
      status.textContent = "Checking the menu…";
      try {
        const answer = await call("assistant", {
          method: "POST",
          data: { question, avoid: askedWith, confirmed, context },
        });
        if (!live()) return;
        if (
          (!supplied &&
            input.value.trim() &&
            input.value.trim() !== question) ||
          JSON.stringify([...selected]) !== JSON.stringify(askedWith)
        ) {
          status.textContent =
            "Your request changed. Choose Find dishes to search again.";
          return;
        }
        last = { question, answer };
        if (answer.unresolved) {
          unresolvedRequest = question;
          context = null;
        } else if (!answer.needs_confirmation) {
          if (answer.items.length || answer.intent === "search") {
            context = {
              item_ids: answer.items.slice(0, 2000).map((row) => row.id),
              limits: answer.limits,
            };
          }
          turns.push(question);
          if (turns.length > 6) turns.shift();
          draft = "";
          input.value = "";
          input.placeholder = context?.item_ids.length
            ? "Ask a follow-up, or search for another dish…"
            : "Try a different dish, ingredient or course…";
        }
        shown = 4;
        selected = new Set(answer.avoid);
        syncFilters();
        status.textContent = answer.needs_confirmation
          ? "Check your allergy filters below."
          : answer.items.length +
            (answer.items.length === 1 ? " menu match." : " menu matches.");
        draw();
      } catch (error) {
        if (live()) {
          status.textContent = error.message;
          draw();
        }
      } finally {
        results.removeAttribute("aria-busy");
        busy = false;
        submit.disabled = false;
        input.readOnly = false;
      }
    }
    function card(row) {
      const recorded = row.recipe_status !== "unreviewed";
      const dish = button(
        canOrder() ? "View dish" : "Recipe details",
        () => onDish(row.id),
        "btn light small",
      );
      return h(
        "article",
        { class: "ai-dish" },
        h(
          "div",
          { class: "split" },
          h("h3", {}, row.name),
          h("strong", {}, cash(row.price)),
        ),
        h(
          "p",
          { class: "ai-facts" },
          [
            row.category,
            row.dietary !== "unspecified" && row.dietary,
            row.minutes ? row.minutes + " min" : "Prep time unlisted",
          ]
            .filter(Boolean)
            .join(" · "),
        ),
        h("p", {}, row.ingredients || "Ingredients haven’t been recorded."),
        h(
          "small",
          {},
          recorded
            ? (row.recipe_status === "sample"
                ? "Sample recipe"
                : "Kitchen recipe") +
                " · Declared allergens: " +
                (format(row.allergens) || "none listed") +
                " · Possible traces: " +
                (format(row.may_contain) || "none recorded")
            : "Allergen record awaiting kitchen review.",
        ),
        dish,
      );
    }
    function draw() {
      results.replaceChildren();
      trail.hidden = !turns.length;
      trail.replaceChildren(
        h("summary", {}, "Recent questions (" + turns.length + ")"),
        h(
          "ol",
          {},
          turns.map((text) => h("li", {}, text)),
        ),
      );
      suggestions.hidden = !!last || !!unresolvedRequest;
      if (!last && unresolvedRequest) {
        results.append(
          h(
            "p",
            { class: "ai-caution" },
            "The kitchen still needs to check your earlier request.",
          ),
          button(
            "Ask the kitchen",
            () =>
              onStaff("Please check these ingredients: " + unresolvedRequest),
            "btn light small",
          ),
        );
        return;
      }
      if (!last) return;
      const { answer, question } = last;
      results.append(
        h("p", { class: "ai-asked" }, "You asked", h("strong", {}, question)),
        h(
          "h2",
          {},
          answer.needs_confirmation
            ? "Check your filters"
            : answer.intent === "compare"
              ? "Dish comparison"
              : answer.items.length
                ? "From the menu"
                : "About your request",
        ),
        h("p", {}, answer.message),
      );
      if (answer.needs_confirmation) {
        results.append(
          h(
            "p",
            { class: "ai-selection" },
            format([...selected]) || "Choose your filters above.",
          ),
          button("Use these allergy filters", () => find(true, question)),
        );
      }
      if (answer.preparation_note)
        results.append(
          h("p", { class: "ai-caution" }, answer.preparation_note),
        );
      if (answer.unresolved)
        results.append(
          button("Edit allergy request", () => {
            unresolvedRequest = "";
            last = null;
            context = null;
            updateDraft(question);
            syncFilters();
            draw();
            input.focus();
            status.textContent = "Name each ingredient to avoid, then choose Find dishes.";
          }, "btn light small"),
        );
      if (answer.ask_staff)
        results.append(
          button(
            "Ask the kitchen",
            () =>
              onStaff(
                "Allergy / ingredients: " +
                  (selected.size ? format([...selected]) + ". " : "") +
                  question,
              ),
            "btn light small",
          ),
        );
      if (answer.items.length) {
        results.append(
          h(
            "div",
            {
              class:
                "ai-dish-list" +
                (answer.intent === "compare" ? " ai-compare" : ""),
            },
            answer.items.slice(0, shown).map(card),
          ),
        );
        if (shown < answer.items.length)
          results.append(
            button(
              "Show more (" + (answer.items.length - shown) + ")",
              () => {
                shown += 6;
                draw();
              },
              "btn light",
            ),
          );
      }
      if (answer.items.length > 2000)
        results.append(
          h(
            "small",
            { class: "muted" },
            "Follow-ups cover the first 2,000 matches. Narrow the search for a shorter list.",
          ),
        );
      if (answer.items.length) {
        const prompts =
          answer.items.length > 1
            ? [
                "Cheapest of these",
                "Quickest of these",
                "Compare the first two",
              ]
            : ["What’s in the first one?"];
        results.append(
          h(
            "div",
            { class: "ai-examples", "aria-label": "Follow-up questions" },
            prompts.map((q) => button(q, () => find(false, q), "chip")),
          ),
        );
      }
      if ("speechSynthesis" in window && window.SpeechSynthesisUtterance) {
        results.append(
          button(
            "Read answer aloud",
            () => {
              window.speechSynthesis.cancel();
              const spoken = [
                answer.message,
                answer.preparation_note,
                answer.items
                  .slice(0, 4)
                  .map(
                    (i) =>
                      i.name +
                      ", " +
                      cash(i.price) +
                      (i.minutes ? ", " + i.minutes + " minutes" : ""),
                  )
                  .join(", "),
              ]
                .filter(Boolean)
                .join(" ");
              const speech = new SpeechSynthesisUtterance(spoken);
              speech.lang = "en-IN";
              window.speechSynthesis.speak(speech);
            },
            "btn quiet small",
          ),
        );
      }
      const source =
        answer.mode === "Groq" ? "Groq · restaurant menu" : answer.mode;
      results.append(h("small", { class: "muted" }, source));
    }
    const voice = h("div", { class: "ai-voice" });
    const voiceOptions = h(
      "details",
      { class: "ai-voice-options" },
      h("summary", {}, "Voice options"),
      voice,
    );
    let voiceAction;
    const Recognizer =
      window.SpeechRecognition || window.webkitSpeechRecognition;
    const secure = window.isSecureContext ?? location.protocol === "https:";
    if (Recognizer && secure) {
      const lang = field("Speech language", "speech_language", {
        choices: [
          ["en-IN", "English (India)"],
          ["hi-IN", "हिन्दी"],
        ],
        value: language,
      });
      lang.onchange = () => {
        language = lang.querySelector("select").value;
      };
      const speak = button(
        "Speak",
        () => {
          if (activeMic) {
            activeMic.stop();
            return;
          }
          const mic = new Recognizer();
          mic.lang = language;
          mic.interimResults = false;
          mic.continuous = false;
          let delivered = false;
          mic.onresult = (e) => {
            if (!live()) return;
            const transcript = Array.from(e.results)
              .map((r) => r[0].transcript)
              .join(" ")
              .trim();
            if (!transcript || transcript.length > 400) {
              status.textContent = "Try a shorter request or type it.";
              return;
            }
            updateDraft(transcript);
            delivered = true;
            status.textContent =
              "Check the words, especially food names, then choose Find dishes.";
            input.focus();
          };
          mic.onerror = (e) => {
            if (!live()) return;
            delivered = true;
            status.textContent =
              e.error === "not-allowed"
                ? "Microphone access was declined. Type or use keyboard dictation."
                : "Speech recognition is unavailable. Use keyboard dictation or type your request.";
          };
          mic.onend = () => {
            if (!live()) return;
            activeMic = null;
            speak.textContent = "Speak";
            speak.setAttribute("aria-pressed", "false");
            if (!delivered)
              status.textContent =
                "No words captured. Try again or type your request.";
          };
          mic.start();
          activeMic = mic;
          speak.textContent = "Stop listening";
          speak.setAttribute("aria-pressed", "true");
          status.textContent = "Listening…";
        },
        "btn light",
      );
      speak.setAttribute("aria-pressed", "false");
      voiceAction = speak;
      voice.append(
        lang,
        h(
          "small",
          { class: "muted" },
          "Live dictation uses your browser’s speech service.",
        ),
      );
    } else {
      voiceAction = button(
        "Dictate",
        () => {
          input.focus();
          status.textContent =
            "Tap the microphone on your phone keyboard, then review your words before searching.";
        },
        "btn light",
      );
      voice.append(
        h(
          "p",
          { class: "muted" },
          "To speak here, tap the microphone on your phone keyboard and dictate into the question box.",
        ),
      );
    }
    if (catalog.guide.groq) {
      const picker = h("input", {
        type: "file",
        accept: Object.keys(fileTypes)
          .map((ext) => "." + ext)
          .join(","),
        "aria-label": "Choose audio recording",
      });
      const capture = h("input", {
        type: "file",
        accept: "audio/*",
        capture: "user",
        hidden: true,
      });
      let clip;
      const sendClip = button(
        "Transcribe with Groq",
        async () => {
          const file = clip;
          if (!file) return;
          if (!file.size) {
            status.textContent =
              "This recording is empty. Try another voice note.";
            return;
          }
          if (file.size > 4 * 1024 * 1024) {
            status.textContent = "Choose a voice note up to 4 MB.";
            return;
          }
          status.textContent = "Transcribing your voice note…";
          try {
            const extension = file.name.split(".").pop().toLowerCase();
            const media = Object.hasOwn(fileTypes, extension)
              ? fileTypes[extension]
              : file.type;
            if (extension === "aac" || media === "audio/aac") {
              status.textContent =
                "Choose an M4A, WAV, MP3 or WebM recording for Groq.";
              return;
            }
            const result = await call("assistant/transcribe", {
              method: "POST",
              bytes: file,
              contentType: media,
            });
            if (live()) {
              updateDraft(result.transcript);
              input.focus();
              status.textContent =
                "Check the transcript, especially allergies, then choose Find dishes.";
            }
          } catch (error) {
            if (live()) status.textContent = error.message;
          }
        },
        "btn light small",
      );
      const row = h("div", { hidden: true }, sendClip);
      const chosen = h("small", { class: "muted" });
      const record = button(
        "Record a voice note",
        () => capture.click(),
        "btn light",
      );
      if (!(Recognizer && secure)) voiceAction = record;
      const clipPanel = h(
        "details",
        { class: "ai-clip" },
        h("summary", {}, "Use a voice note"),
      );
      function selectClip(event) {
        clip = event.target.files[0];
        chosen.textContent = clip ? clip.name : "";
        row.hidden = !clip;
        if (clip) {
          voiceOptions.open = true;
          clipPanel.open = true;
          status.textContent =
            "Your voice note is ready. Choose Transcribe with Groq to send it.";
        }
      }
      picker.onchange = capture.onchange = selectClip;
      clipPanel.append(
        h(
          "p",
          {},
          "Record or choose audio up to 4 MB. Choosing Transcribe sends it to Groq.",
        ),
        capture,
        picker,
        chosen,
        row,
      );
      if (voiceAction !== record) clipPanel.insertBefore(record, capture);
      voice.append(clipPanel);
    }
    const form = h(
      "form",
      { class: "ai-composer" },
      h("label", { for: "ai-question" }, "Your question"),
      input,
      actions(submit, voiceAction),
      filterPanel,
      voiceOptions,
      catalog.guide.external &&
        h(
          "small",
          { class: "muted" },
          catalog.guide.groq
            ? "Groq interprets menu questions. Dish details come from this restaurant’s menu."
            : "Your menu request may be sent to the restaurant’s AI provider.",
        ),
      status,
    );
    form.onsubmit = (e) => {
      e.preventDefault();
      if (!input.value.trim() && !selected.size) {
        input.focus();
        status.textContent = "Enter a question or choose an allergy filter.";
        return;
      }
      find(false);
    };
    for (const [label, question] of examples)
      suggestions.append(
        button(
          label,
          () => {
            updateDraft(question);
            return find(false, question);
          },
          "chip",
        ),
      );
    const reset = button(
      "New search",
      () => {
        if (busy) return;
        if (last?.answer.needs_confirmation) {
          status.textContent =
            "Confirm the allergy filters below or choose Clear filters.";
          return;
        }
        if (activeMic) activeMic.abort();
        window.speechSynthesis?.cancel();
        turns.length = 0;
        context = null;
        draft = "";
        input.value = "";
        last = null;
        shown = 4;
        status.textContent = unresolvedRequest
          ? "Review the ingredient check below."
          : selected.size
            ? "Starting fresh with your selected allergy filters."
            : "";
        input.placeholder = "What sounds good, or what do you need to avoid?";
        draw();
        input.focus();
      },
      "btn quiet small",
    );
    draw();
    return h(
      "div",
      { class: "ai-page stack" },
      h(
        "header",
        { class: "section-head" },
        h("div", { class: "split" }, h("h1", { class: "guide-title" }, wordmark(), " ", h("span", { class: "guide-ai" }, "AI")), reset),
        h(
          "p",
          {},
          "Find a dish, compare prices or check the kitchen’s ingredient notes at " +
            catalog.restaurant.name +
            ".",
        ),
      ),
      form,
      suggestions,
      results,
      trail,
    );
  }
  return { pane, leave };
}
