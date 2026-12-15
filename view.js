export default function ({parentElement, data, setTriggerValue}) {
  const $ = selector => parentElement.querySelector(selector);
  const form = $("form");
  const examples = [$("#first"), $("#second")];

  if (!$(".fields").children.length) {
    Object.entries(data.groups).forEach(([title, fields], index) => {
      const section = document.createElement("section");
      section.innerHTML = `<h3><small>0${index + 1}</small>${title}</h3>`;
      for (const [key, label, min, max, options] of fields) {
        const field = document.createElement("label");
        field.textContent = label;
        const control = document.createElement(options ? "select" : "input");
        control.name = key;
        if (options) {
          options.forEach((text, i) => control.add(new Option(text, min + i)));
        } else {
          control.type = "number";
          control.required = true;
          control.min = min;
          control.max = max;
          control.step = key === "Customer Value" ? "any" : "1";
          control.title = `${min} – ${max}`;
        }
        control.value = data.response.values[key];
        field.append(control);
        section.append(field);
      }
      $(".fields").append(section);
    });
  }

  const matches = row => Object.entries(row).every(([key, v]) =>
    form.elements.namedItem(key).value === String(v));
  function show(title, detail) {
    $("#verdict").textContent = title;
    $("#detail").textContent = detail;
    examples.forEach((button, i) => button.setAttribute("aria-pressed", matches(data.examples[i])));
  }
  function edited() {
    show("Ready to predict", "Select Predict churn to check this customer’s profile.");
  }
  function load(index) {
    for (const [key, v] of Object.entries(data.examples[index])) {
      form.elements.namedItem(key).value = v;
    }
    edited();
  }
  examples.forEach((button, i) => button.onclick = () => load(i));
  $("#reset").onclick = () => load(0);
  $("#about").onclick = () => $("dialog").showModal();
  $("#close").onclick = () => $("dialog").close();
  form.oninput = edited;
  form.onsubmit = event => {
    event.preventDefault();
    const values = Object.fromEntries([...new FormData(form)].map(([k, v]) => [k, Number(v)]));
    show("Predicting…", "Checking the customer profile.");
    setTriggerValue("submit", values);
    $("aside").scrollIntoView({block: "nearest"});
  };

  const result = data.response;
  if (!matches(result.values)) edited();
  else if (result.error) show("Check inputs", result.error);
  else if (result.churn) show("Likely to leave", "This customer is at risk of cancelling the service.");
  else show("Likely to stay", "This customer is expected to keep using the service.");

  const canvas = $("canvas");
  const observer = new ResizeObserver(() => {
    const w = canvas.clientWidth, h = canvas.clientHeight;
    canvas.width = w * 2;
    canvas.height = h * 2;
    const ctx = canvas.getContext("2d");
    ctx.scale(2, 2);
    ctx.fillStyle = "#626d1e";
    for (let y = 3; y < h; y += 6) {
      for (let x = 3; x < w; x += 6) {
        const r = Math.hypot(x - w * .74, y - h * 1.09);
        const radius = 3.6 * (.54 + .46 * Math.cos(r / 12)) * Math.min(1, y / h * 2.1);
        ctx.beginPath();
        ctx.arc(x, y, radius, 0, 2 * Math.PI);
        ctx.fill();
      }
    }
  });
  observer.observe(canvas);
  return () => observer.disconnect();
}
