(function () {
    const MAX_IMAGES = 4;
    const MAX_IMAGE_BYTES = 5 * 1024 * 1024;
    const MAX_VIDEO_BYTES = 30 * 1024 * 1024;
    const MAX_VIDEO_SECONDS = 60;

    document.querySelectorAll('form[data-media-form]').forEach(init);

    function readDuration(file) {
        return new Promise((resolve) => {
            const probe = document.createElement('video');
            probe.preload = 'metadata';
            probe.onloadedmetadata = () => {
                URL.revokeObjectURL(probe.src);
                resolve(probe.duration);
            };
            probe.onerror = () => {
                URL.revokeObjectURL(probe.src);
                resolve(null); // the browser can't read it, so let the server decide
            };
            probe.src = URL.createObjectURL(file);
        });
    }

    function init(form) {
        const imageInput = form.querySelector('input[type="file"][name="images"]');
        const videoInput = form.querySelector('input[type="file"][name="video"]');
        const imageTrigger = form.querySelector('[data-pick-images]');
        const videoTrigger = form.querySelector('[data-pick-video]');
        const previews = form.querySelector('[data-image-previews]');
        const textarea = form.querySelector('textarea[name="body"]');
        const submit = form.querySelector('button[type="submit"]');
        if (!imageInput || !imageTrigger || !previews) return;

        let images = [];
        let video = null;

        imageTrigger.addEventListener('click', () => {
            if (video) {
                alert('A post can have photos or one video. Remove the video first.');
                return;
            }
            imageInput.click();
        });

        if (videoTrigger && videoInput) {
            videoTrigger.addEventListener('click', () => {
                if (images.length) {
                    alert('A post can have photos or one video. Remove the photos first.');
                    return;
                }
                videoInput.click();
            });

            videoInput.addEventListener('change', async () => {
                const file = videoInput.files[0];
                if (!file) return;

                if (file.size > MAX_VIDEO_BYTES) {
                    alert('Videos can be up to 30 MB.');
                    videoInput.value = '';
                    return;
                }
                const seconds = await readDuration(file);
                if (seconds !== null && seconds > MAX_VIDEO_SECONDS) {
                    alert('Videos can be up to ' + MAX_VIDEO_SECONDS + ' seconds.');
                    videoInput.value = '';
                    return;
                }
                video = file;
                render();
                updateSubmit();
            });
        }

        imageInput.addEventListener('change', () => {
            for (const file of Array.from(imageInput.files)) {
                if (images.length >= MAX_IMAGES) {
                    alert('You can attach up to ' + MAX_IMAGES + ' images.');
                    break;
                }
                if (!file.type.startsWith('image/')) continue;
                if (file.size > MAX_IMAGE_BYTES) {
                    alert(file.name + ' is larger than 5 MB.');
                    continue;
                }
                images.push(file);
            }
            syncImages();
        });

        if (textarea) textarea.addEventListener('input', updateSubmit);

        // A file input can't drop one file, so rebuild its list from our array
        function syncImages() {
            const transfer = new DataTransfer();
            images.forEach((f) => transfer.items.add(f));
            imageInput.files = transfer.files;
            render();
            updateSubmit();
        }

        function render() {
            previews.querySelectorAll('img, video').forEach((el) => URL.revokeObjectURL(el.src));
            previews.innerHTML = '';

            images.forEach((file, index) => {
                const item = document.createElement('div');
                item.className = 'preview-item';

                const img = document.createElement('img');
                img.src = URL.createObjectURL(file);
                img.alt = '';

                item.append(img, removeButton(() => {
                    images.splice(index, 1);
                    syncImages();
                }));
                previews.append(item);
            });

            if (video) {
                const item = document.createElement('div');
                item.className = 'preview-item';

                const clip = document.createElement('video');
                clip.src = URL.createObjectURL(video) + '#t=0.1';
                clip.muted = true;
                clip.playsInline = true;
                clip.preload = 'metadata';

                const badge = document.createElement('span');
                badge.className = 'preview-badge';
                badge.textContent = 'Video';

                item.append(clip, badge, removeButton(() => {
                    video = null;
                    videoInput.value = '';
                    render();
                    updateSubmit();
                }));
                previews.append(item);
            }
        }

        function removeButton(onClick) {
            const btn = document.createElement('button');
            btn.type = 'button';
            btn.className = 'preview-remove';
            btn.setAttribute('aria-label', 'Remove attachment');
            btn.textContent = '×';
            btn.addEventListener('click', onClick);
            return btn;
        }

        function updateSubmit() {
            if (!submit) return;
            const hasText = textarea && textarea.value.trim().length > 0;
            submit.disabled = !(hasText || images.length > 0 || video);
        }

        updateSubmit();
    }
})();