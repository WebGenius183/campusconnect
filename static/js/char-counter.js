document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll("textarea[maxlength]").forEach((textarea) => {
    const max = textarea.maxLength;

    const counter = document.createElement("small");
    counter.className = "char-counter";
    textarea.insertAdjacentElement("afterend", counter);

    const update = () => {
      const left = max - textarea.value.length;
      counter.textContent = `${left} characters left`;
      counter.style.color = left < 20 ? "crimson" : "";
    };

    textarea.addEventListener("input", update);
    update();
  });
});