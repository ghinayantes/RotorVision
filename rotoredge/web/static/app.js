const $ = (id) => document.getElementById(id);

function el(tag, props = {}, text) {
  const node = Object.assign(document.createElement(tag), props);
  if (text !== undefined) node.textContent = text;
  return node;
}

let dragging = false;    // jangan timpa slider saat sedang digeser

async function api(path, body) {
  const res = await fetch(path, body === undefined ? {} : {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  if (!res.ok) throw new Error(res.statusText);
  return res.json();
}

function renderMethods(s) {
  const box = $("methods");
  if (box.childElementCount !== s.methods.length) {
    box.replaceChildren(...s.methods.map((name) => {
      const b = el("button", { type: "button", role: "radio" }, name);
      b.addEventListener("click", () => api("/api/settings", { method: name }).then(render));
      return b;
    }));
  }
  [...box.children].forEach((b) => b.setAttribute("aria-checked", b.textContent === s.method));

  const info = s.info[s.method];
  $("method-info").replaceChildren(
    el("dt", {}, "Prinsip kerja"), el("dd", {}, info.ringkas),
    el("dt", {}, "Informasi yang digunakan"), el("dd", {}, info.melihat),
    el("dt", {}, "Keterbatasan"), el("dd", {}, info.kelemahan),
    el("dt", {}, "Rujukan"),
    ...info.sumber.map((ref) => el("dd", { className: "ref" }, ref)),
  );
}

function summarize(s) {
  const n = s.objects.length;
  const q = s.objects.filter((o) => o.segi_empat).length;
  if (n === 0) {
    return "Belum terdapat objek yang terdeteksi. Turunkan nilai batas kekuatan tepi, " +
      "dekatkan objek ke kamera, atau gunakan latar dengan warna yang berbeda dari objek.";
  }
  let text = `Terdeteksi ${n} objek dengan batas yang jelas.`;
  if (q) text += ` ${q === 1 ? "Satu" : `Sebanyak ${q}`} di antaranya berbentuk segi empat, misalnya kertas, buku, atau layar.`;
  if (q) text += " Segi empat terbesar ditampilkan lurus di panel \"Segi empat diluruskan\".";
  if (s.method === "Rotor") {
    text += " Metode rotor hanya peka terhadap perbedaan warna, sehingga batas antara hitam dan putih tidak ditampilkan.";
  }
  if (s.method === "Rotor + kecerahan") {
    text += " Metode gabungan menangkap perubahan warna dan perubahan kecerahan sekaligus.";
  }
  if (s.method === "Sobel grayscale") {
    text += " Metode ini hanya mengukur perubahan kecerahan, sehingga dua warna dengan kecerahan yang sama tidak dapat dibedakan.";
  }
  return text;
}

function renderDetections(s) {
  $("stat-objects").textContent = s.objects.length;
  $("stat-quads").textContent = s.objects.filter((o) => o.segi_empat).length;
  $("stat-ms").textContent = s.ms.toFixed(1);
  $("stat-fps").textContent = s.fps.toFixed(0);
  $("summary").textContent = summarize(s);
  $("objects").replaceChildren(...s.objects.map((o) => {
    const li = el("li");
    li.append(
      el("span", { className: "num" }, String(o.no)),
      el("span", {}, o.segi_empat ? "Segi empat" : `Bentuk lain (${o.sudut} titik sudut)`),
      el("span", { className: "meta" }, `${o.luas_persen}% bidang, ${o.posisi}`),
    );
    return li;
  }));
}

function showAlert(text) {
  $("alert").hidden = !text;
  $("alert").textContent = text || "";
}

function render(s) {
  showAlert(s.error);
  renderMethods(s);
  if (!dragging) {
    $("threshold").value = s.threshold;
    $("threshold-value").textContent = s.threshold;
  }
  renderDetections(s);
}

async function poll() {
  try {
    render(await api("/api/state"));
  } catch {
    showAlert("Program tidak merespons. Pastikan perintah python main.py masih berjalan di terminal.");
  }
  setTimeout(poll, 400);
}

let pending;
$("threshold").addEventListener("input", (e) => {
  dragging = true;
  $("threshold-value").textContent = e.target.value;
  clearTimeout(pending);
  pending = setTimeout(() => api("/api/settings", { threshold: Number(e.target.value) }), 80);
});
$("threshold").addEventListener("change", () => { dragging = false; });

$("snapshot").addEventListener("click", async () => {
  const btn = $("snapshot");
  btn.disabled = true;
  try {
    const { paths } = await api("/api/snapshot", {});
    $("snapshot-msg").textContent = paths.length
      ? `Sebanyak ${paths.length} gambar telah disimpan di folder docs/snapshots.`
      : "Belum terdapat gambar dari kamera.";
  } catch {
    $("snapshot-msg").textContent = "Gambar gagal disimpan.";
  } finally {
    btn.disabled = false;
  }
});

poll();
