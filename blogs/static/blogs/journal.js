// 不依赖脚本提交表单。目录在跳转和按 Esc 后收起。
const directory = document.querySelector(".directory");
if (directory) {
    document.addEventListener("click", (event) => {
        if (!directory.contains(event.target) || event.target.closest("a")) {
            directory.open = false;
        }
    });
    document.addEventListener("keydown", (event) => {
        if (event.key === "Escape" && directory.open) {
            directory.open = false;
            directory.querySelector("summary").focus();
        }
    });
}

const editor = document.querySelector("[data-editor]");
if (editor) {
    const field = editor.elements.text;
    const count = editor.querySelector(".length");
    const refresh = () => {
        count.textContent = Array.from(field.value.replace(/\s/g, "")).length + " 字";
    };
    field.addEventListener("input", refresh);
    refresh();
}
