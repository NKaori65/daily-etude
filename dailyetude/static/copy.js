document.querySelectorAll("button[data-copy]").forEach((button) => {
    const status = document.getElementById(button.dataset.status);
    button.addEventListener("click", async () => {
        try {
            await navigator.clipboard.writeText(document.getElementById(button.dataset.copy).value);
            status.textContent = "コピーしました";
        } catch {
            status.textContent = "コピーできませんでした。欄を選んでコピーしてください";
        }
    });
});