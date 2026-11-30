const ui = new WebUI();

let voiceEnabled = false;
let lastReport = "";

// Create the interface
function createInterface() {
  document.body.innerHTML = `
    <main id="rescue-station">

      <h1>RESCUE STATION</h1>
      <p>EXTRATERRESTRIAL COMMUNICATION SYSTEM</p>

      <p id="connection">CONNECTING...</p>

      <button id="voice">ENABLE VOICE</button>

      <h3>PLANET CONDITIONS</h3>

      <button id="day">DAY MODE</button>
      <button id="night">NIGHT MODE</button>

      <p id="conditions">Waiting for data...</p>

      <h3>OUTGOING SIGNAL</h3>
      <h2 id="sequence">—</h2>

      <button id="buttonA">A ·</button>
      <button id="buttonB">B −</button>
      <button id="buttonC">C TRANSMIT</button>

      <h3>COMMUNICATION PROTOCOL</h3>

      <p>A A A — SOS</p>
      <p>A B — WATER</p>
      <p>B A — INJURED</p>
      <p>B B — DANGER</p>
      <p>A B B — ALIVE</p>

      <hr>

      <h2 id="transmission">
        AWAITING TRANSMISSION
      </h2>

      <p id="signal">SIGNAL: —</p>

      <h2 id="headline">
        Rescue station standing by.
      </h2>

      <p id="report">
        Enter a communication code and press C.
      </p>

      <p id="sound"></p>
      <p id="confidence"></p>
      <p id="reason"></p>

      <button id="replay">REPLAY VOICE</button>

    </main>
  `;

  document.getElementById("voice").onclick = () => {
    voiceEnabled = true;
    speak("Rescue station online. Voice communication enabled.");

    document.getElementById("voice").textContent =
      "VOICE ENABLED";
  };

  document.getElementById("replay").onclick = () => {
    voiceEnabled = true;
    if (lastReport) speak(lastReport);
  };

  document.getElementById("buttonA").onclick = () => {
    ui.send_message("press", { key: "A" });
  };

  document.getElementById("buttonB").onclick = () => {
    ui.send_message("press", { key: "B" });
  };

  document.getElementById("buttonC").onclick = () => {
    ui.send_message("press", { key: "C" });
  };

  document.getElementById("day").onclick = () => {
    ui.send_message("conditions", { preset: "day" });
  };

  document.getElementById("night").onclick = () => {
    ui.send_message("conditions", { preset: "night" });
  };
}

// Voice communication
function speak(message) {
  if (!voiceEnabled) return;

  if (!("speechSynthesis" in window)) {
    console.log("Speech synthesis unavailable.");
    return;
  }

  window.speechSynthesis.cancel();

  const speech = new SpeechSynthesisUtterance(message);

  speech.lang = "en-US";
  speech.rate = 0.85;
  speech.pitch = 0.8;
  speech.volume = 1;

  const voices = window.speechSynthesis.getVoices();

  const selectedVoice = voices.find(
    voice => voice.lang === "en-US" && voice.localService
  );

  if (selectedVoice) {
    speech.voice = selectedVoice;
  }

  window.speechSynthesis.speak(speech);
}

// Convert symbols into A and B
function convertSignal(sequence) {
  if (!sequence) return "—";

  return sequence
    .split("")
    .map(symbol => symbol === "." ? "A" : "B")
    .join(" ");
}

// Receive transmission result
function showTransmission(data) {
  let status;
  let color;
  let sound;

  if (data.status === "success") {
    status = "SUCCESSFUL";
    color = "#54e69c";
    sound = "Two confirmation beeps";
  } else if (data.status === "interference") {
    status = "INTERFERENCE";
    color = "#ffb347";
    sound = "Three interrupted beeps";
  } else {
    status = "FAILED";
    color = "#ff4545";
    sound = "Low warning tone";
  }

  const title = document.getElementById("transmission");

  title.textContent =
    "TRANSMISSION " + data.transmission + " // " + status;

  title.style.color = color;

  document.getElementById("signal").textContent =
    "SIGNAL: " + (data.signal || "—");

  const report = data.report || "No response received.";

  const firstSentence = report.match(/^[^.!?\n]+[.!?]?/);

  const headline = firstSentence
    ? firstSentence[0]
    : report;

  const remaining = report
    .slice(headline.length)
    .trim();

  document.getElementById("headline").textContent =
    headline;

  document.getElementById("headline").style.color =
    color;

  document.getElementById("report").textContent =
    remaining;

  document.getElementById("sound").textContent =
    "SOUND: " + sound;

  document.getElementById("confidence").textContent =
    "DECODING CONFIDENCE: " +
    (data.confidence || "unknown").toUpperCase();

  document.getElementById("reason").textContent =
    data.why || "";

  lastReport = report;

  // Allow the buzzer to begin before the voice
  setTimeout(() => {
    speak(report);
  }, 1200);
}

// Initialize interface
createInterface();

// Connection established
ui.on_connect(() => {
  document.getElementById("connection").textContent =
    "● RESCUE STATION ONLINE";

  document.getElementById("connection").style.color =
    "#54e69c";

  ui.send_message("conditions", { preset: "day" });
});

// Receive button sequence from Python
ui.on_message("sequence", data => {
  document.getElementById("sequence").textContent =
    convertSignal(data.sequence);
});

// Receive planet conditions
ui.on_message("conditions", data => {
  document.getElementById("conditions").textContent =
    data.conditions;
});

// Receive final rescue station response
ui.on_message("decoded", data => {
  showTransmission(data);
});