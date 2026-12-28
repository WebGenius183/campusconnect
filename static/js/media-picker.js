(function () {
    const MAX_FILES = 4;
    const MAX_BYTES = 5 * 1024 * 1024;

    document.querySelectorAll('form[data-media-form]').forEach(init);

    function init(form) {
        const input = form.querySelector('input[type="file"][name="images"]');
        const trigger = form.querySelector('[data-pick-images]');
        const previews = form.querySelector('[data-image-previews]');
        const textarea = form.querySelector('textarea[name="body"]');
        const submit = form.querySelector('button[type="submit"]');
        if (!input || !trigger || !previews) return;

        let files = [];

        trigger.addEventListener('click', () => input.click());

        input.addEventListener('change', () => {
            for (const file of Array.from(input.files)) {
                if (files.length >= MAX_FILES) {
                    alert('You can attach up to ' + MAX_FILES + ' images.');
                    break;
                }
                if (!file.type.startsWith('image/')) continue;
                if (file.size > MAX_BYTES) {
                    alert(file.name + ' is larger than 5 MB.');
                    continue;
                }
                files.push(file);
            }
            sync();
        });

        if (textarea) textarea.addEventListener('input', updateSubmit);

        // Put our list back into the real input, so the browser submits it
        function sync() {
            const transfer = new DataTransfer();
            files.forEach((f) => transfer.items.add(f));
            input.files = transfer.files;
            render();
            updateSubmit();
        }

        function render() {
            previews.querySelectorAll('img').forEach((img) => URL.revokeObjectURL(img.src));
            previews.innerHTML = '';

            files.forEach((file, index) => {
                const item = document.createElement('div');
                item.className = 'preview-item';

                const img = document.createElement('img');
                img.src = URL.createObjectURL(file);
                img.alt = '';

                const remove = document.createElement('button');
                remove.type = 'button';
                remove.className = 'preview-remove';
                remove.setAttribute('aria-label', 'Remove image');
                remove.textContent = '×';
                remove.addEventListener('click', () => {
                    files.splice(index, 1);
                    sync();
                });

                item.append(img, remove);
                previews.append(item);
            });
        }

        function updateSubmit() {
            if (!submit) return;
            const hasText = textarea && textarea.value.trim().length > 0;
            submit.disabled = !(hasText || files.length > 0);
        }

        updateSubmit();
    }
})();