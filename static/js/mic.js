// Runs beside the page: hands the sound of the microphone to voice.js in small pieces.
registerProcessor("mic", class extends AudioWorkletProcessor {
  process(inputs) {
    if (inputs[0][0]) this.port.postMessage(inputs[0][0].slice());
    return true;
  }
});
