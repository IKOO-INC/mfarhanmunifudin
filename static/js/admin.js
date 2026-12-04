/* Admin asset manager helpers */

function showToast(message, type) {
    var toast = document.getElementById('toast');
    if (!toast) return;
    toast.textContent = message;
    toast.className = 'toast show ' + (type || '');
    clearTimeout(toast._timer);
    toast._timer = setTimeout(function () {
        toast.className = 'toast ' + (type || '');
    }, 2600);
}

async function saveAsset(key, url) {
    var res = await fetch('/admin/api/assets', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ updates: { [key]: url } })
    });
    if (res.status === 401) {
        showToast('Session berakhir, silakan login ulang', 'err');
        setTimeout(function () { window.location.href = '/admin/login'; }, 1200);
        return false;
    }
    var data = await res.json();
    if (!data.ok) {
        showToast('Gagal menyimpan', 'err');
        return false;
    }
    var extra = [];
    if (!data.saved_to_file) extra.push('file tidak tersimpan (ephemeral FS)');
    if (data.vercel) extra.push('Vercel: ' + data.vercel);
    showToast('Sudah disimpan' + (extra.length ? ' · ' + extra.join(', ') : ''), 'ok');
    return true;
}

document.addEventListener('click', async function (e) {
    var saveBtn = e.target.closest('[data-save]');
    var resetBtn = e.target.closest('[data-reset]');
    var row = e.target.closest('tr[data-key]');

    if (saveBtn && row) {
        var input = row.querySelector('.input-url');
        var url = input.value.trim();
        var key = saveBtn.getAttribute('data-save');
        var ok = await saveAsset(key, url);
        if (ok) {
            var currentCell = row.querySelector('.cell-current .current-text');
            var thumb = row.querySelector('.cell-current .thumb');
            var original = row.getAttribute('data-original');
            if (url) {
                currentCell.textContent = url;
                if (thumb) {
                    thumb.style.display = '';
                    thumb.src = url;
                    thumb.onerror = function () { this.style.display = 'none'; };
                }
                row.setAttribute('data-overridden', '1');
                saveBtn.textContent = 'Simpan';
                if (!row.querySelector('[data-reset]')) {
                    var reset = document.createElement('button');
                    reset.className = 'btn btn-reset';
                    reset.setAttribute('data-reset', key);
                    row.querySelector('.row-actions').appendChild(reset);
                }
            } else {
                currentCell.textContent = original;
                if (thumb) thumb.style.display = '';
                row.setAttribute('data-overridden', '0');
            }
        }
    }

    if (resetBtn && row) {
        var key = resetBtn.getAttribute('data-reset');
        var original = row.getAttribute('data-original');
        var ok = await saveAsset(key, '');
        if (ok) {
            var input2 = row.querySelector('.input-url');
            var currentCell2 = row.querySelector('.cell-current .current-text');
            var thumb2 = row.querySelector('.cell-current .thumb');
            input2.value = '';
            currentCell2.textContent = original;
            if (thumb2) thumb2.style.display = '';
            row.setAttribute('data-overridden', '0');
            resetBtn.remove();
            showToast('Sudah dikembalikan ke URL asli', 'ok');
        }
    }
});

document.getElementById('restore-all')?.addEventListener('click', async function () {
    var rows = document.querySelectorAll('tr[data-key]');
    var updates = {};
    var removed = [];
    rows.forEach(function (row) {
        if (row.getAttribute('data-overridden') === '1') removed.push(row.getAttribute('data-key'));
    });
    if (removed.length === 0) {
        showToast('Tidak ada aset yang diubah', '');
        return;
    }
    var res = await fetch('/admin/api/assets', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ updates: updates, removed: removed })
    });
    if (res.ok) {
        rows.forEach(function (row) {
            var input = row.querySelector('.input-url');
            var currentCell = row.querySelector('.cell-current .current-text');
            var thumb = row.querySelector('.cell-current .thumb');
            var original = row.getAttribute('data-original');
            input.value = '';
            currentCell.textContent = original;
            if (thumb) thumb.style.display = '';
            row.setAttribute('data-overridden', '0');
            var reset = row.querySelector('[data-reset]');
            if (reset) reset.remove();
        });
        showToast('Semua aset dikembalikan ke URL asli', 'ok');
    } else {
        showToast('Gagal mengembalikan', 'err');
    }
});

document.getElementById('asset-search')?.addEventListener('input', function (e) {
    var q = e.target.value.toLowerCase();
    document.querySelectorAll('tr[data-key]').forEach(function (row) {
        var label = row.querySelector('.cell-label').textContent.toLowerCase();
        row.style.display = label.includes(q) ? '' : 'none';
    });
});
