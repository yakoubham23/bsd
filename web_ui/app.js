"use strict";

const tabs = [...document.querySelectorAll('[role="tab"]')];
const panels = [...document.querySelectorAll('[role="tabpanel"]')];
const liveStatus = document.getElementById("live-status");

function activerOnglet(tab, focusTab = false) {
  const targetId = tab.dataset.panel;
  for (const t of tabs) {
    const selected = t === tab;
    t.setAttribute("aria-selected", String(selected));
    t.tabIndex = selected ? 0 : -1;
  }
  for (const p of panels) {
    p.hidden = p.id !== targetId;
  }
  if (focusTab) tab.focus();
}

for (const tab of tabs) {
  tab.addEventListener("click", () => activerOnglet(tab));
  tab.addEventListener("keydown", (e) => {
    const idx = tabs.indexOf(tab);
    let next = -1;
    if (e.key === "ArrowRight") next = (idx + 1) % tabs.length;
    else if (e.key === "ArrowLeft") next = (idx - 1 + tabs.length) % tabs.length;
    else if (e.key === "Home") next = 0;
    else if (e.key === "End") next = tabs.length - 1;
    if (next !== -1) {
      e.preventDefault();
      activerOnglet(tabs[next], true);
    }
  });
}

// Thème (Auto / Clair / Sombre)
const themeBtn = document.getElementById("theme-toggle");
const themes = ["auto", "light", "dark"];
const labelsTheme = { auto: "Thème : Auto", light: "Thème : Clair", dark: "Thème : Sombre" };
let themeIndex = 0;

themeBtn.addEventListener("click", () => {
  themeIndex = (themeIndex + 1) % themes.length;
  const choix = themes[themeIndex];
  if (choix === "auto") {
    document.documentElement.removeAttribute("data-theme");
    themeBtn.setAttribute("aria-pressed", "false");
  } else {
    document.documentElement.setAttribute("data-theme", choix);
    themeBtn.setAttribute("aria-pressed", "true");
  }
  themeBtn.textContent = labelsTheme[choix];
});

function afficherSortie(el, texte, estErreur = false, avertissement = "") {
  el.hidden = false;
  el.classList.toggle("is-error", estErreur);
  el.textContent = avertissement ? `[Avertissement] ${avertissement}\n\n${texte}` : texte;
  liveStatus.textContent = estErreur ? `Erreur : ${texte}` : "Résultat mis à jour.";
}

async function postJSON(url, payload) {
  const res = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  const data = await res.json();
  if (!res.ok) {
    throw new Error(data.erreur || `Erreur HTTP ${res.status}`);
  }
  return data;
}

// Brique 1 · César
const formCesar = document.getElementById("form-cesar");
const outCesar = document.getElementById("out-cesar");
async function execCesar(mode) {
  if (mode !== "brute" && !formCesar.reportValidity()) return;
  const message = document.getElementById("cesar-msg").value;
  if (!message.trim()) {
    formCesar.reportValidity();
    return;
  }
  try {
    const k = document.getElementById("cesar-k").value;
    const data = await postJSON("/api/cesar", { mode, message, k });
    if (mode === "brute") {
      afficherSortie(
        outCesar,
        data.resultats.map((r) => `k=${String(r.k).padStart(2, " ")} : ${r.texte}`).join("\n"),
      );
    } else {
      afficherSortie(outCesar, data.resultat);
    }
  } catch (err) {
    afficherSortie(outCesar, err.message, true);
  }
}
formCesar.addEventListener("submit", (e) => {
  e.preventDefault();
  execCesar("chiffrer");
});

// Brique 1 · Substitution
const formSub = document.getElementById("form-sub");
const outSub = document.getElementById("out-sub");
document.getElementById("btn-gen-sub").addEventListener("click", async () => {
  try {
    const data = await postJSON("/api/substitution", { mode: "generer" });
    document.getElementById("sub-cle").value = data.cle;
  } catch (err) {
    afficherSortie(outSub, err.message, true);
  }
});
async function execSub(mode) {
  if (!formSub.reportValidity()) return;
  try {
    const data = await postJSON("/api/substitution", {
      mode,
      message: document.getElementById("sub-msg").value,
      cle: document.getElementById("sub-cle").value,
    });
    afficherSortie(outSub, data.resultat);
  } catch (err) {
    afficherSortie(outSub, err.message, true);
  }
}
formSub.addEventListener("submit", (e) => {
  e.preventDefault();
  execSub("chiffrer");
});

// Brique 1 · Transposition
const formTrans = document.getElementById("form-trans");
const outTrans = document.getElementById("out-trans");
async function execTrans(mode) {
  if (!formTrans.reportValidity()) return;
  try {
    const data = await postJSON("/api/transposition", {
      mode,
      message: document.getElementById("trans-msg").value,
      mot_cle: document.getElementById("trans-kw").value,
    });
    afficherSortie(outTrans, data.resultat);
  } catch (err) {
    afficherSortie(outTrans, err.message, true);
  }
}
formTrans.addEventListener("submit", (e) => {
  e.preventDefault();
  execTrans("chiffrer");
});

// Brique 2 · Vigenère
const formVig = document.getElementById("form-vig");
const outVig = document.getElementById("out-vig");
async function execVig(mode) {
  if (!formVig.reportValidity()) return;
  try {
    const data = await postJSON("/api/vigenere", {
      mode,
      message: document.getElementById("vig-msg").value,
      cle: document.getElementById("vig-cle").value,
    });
    afficherSortie(outVig, data.resultat);
  } catch (err) {
    afficherSortie(outVig, err.message, true);
  }
}
formVig.addEventListener("submit", (e) => {
  e.preventDefault();
  execVig("chiffrer");
});

const formVigBreak = document.getElementById("form-vig-break");
const outVigBreak = document.getElementById("out-vig-break");
formVigBreak.addEventListener("submit", async (e) => {
  e.preventDefault();
  if (!formVigBreak.reportValidity()) return;
  try {
    const data = await postJSON("/api/vigenere", {
      mode: "casser",
      message: document.getElementById("vig-break-msg").value,
      longueur: document.getElementById("vig-break-len").value,
    });
    afficherSortie(
      outVigBreak,
      `Longueur utilisée : ${data.longueur}\nClé probable      : ${data.cle}\nTexte déchiffré   : ${data.resultat}`,
    );
  } catch (err) {
    afficherSortie(outVigBreak, err.message, true);
  }
});

// Brique 3A · RSA jouet
const formRsaCles = document.getElementById("form-rsa-cles");
const outRsaCles = document.getElementById("out-rsa-cles");
formRsaCles.addEventListener("submit", async (e) => {
  e.preventDefault();
  if (!formRsaCles.reportValidity()) return;
  try {
    const data = await postJSON("/api/rsa/cles", {
      p: document.getElementById("rsa-p").value,
      q: document.getElementById("rsa-q").value,
      e: document.getElementById("rsa-e").value,
    });
    afficherSortie(outRsaCles, `n = ${data.n}\nφ = ${data.phi}\nd = ${data.d}`);
  } catch (err) {
    afficherSortie(outRsaCles, err.message, true);
  }
});

const formRsaNum = document.getElementById("form-rsa-num");
const outRsaNum = document.getElementById("out-rsa-num");
async function execRsaNum(mode) {
  if (!formRsaNum.reportValidity()) return;
  try {
    const data = await postJSON("/api/rsa/nombre", {
      mode,
      valeur: document.getElementById("rsa-num-val").value,
      exposant: document.getElementById("rsa-num-exp").value,
      n: document.getElementById("rsa-num-n").value,
    });
    afficherSortie(outRsaNum, `Résultat : ${data.resultat}`);
  } catch (err) {
    afficherSortie(outRsaNum, err.message, true);
  }
}
formRsaNum.addEventListener("submit", (e) => {
  e.preventDefault();
  execRsaNum("chiffrer");
});

const formRsaMot = document.getElementById("form-rsa-mot");
const outRsaMot = document.getElementById("out-rsa-mot");
async function execRsaMot(mode) {
  if (!formRsaMot.reportValidity()) return;
  const entree = document.getElementById("rsa-mot-txt").value;
  try {
    const payload = {
      mode,
      exposant: document.getElementById("rsa-mot-exp").value,
      n: document.getElementById("rsa-mot-n").value,
    };
    if (mode === "chiffrer") payload.texte = entree;
    else payload.chiffres = entree;
    const data = await postJSON("/api/rsa/mot", payload);
    afficherSortie(outRsaMot, mode === "chiffrer" ? data.texte : data.mot);
  } catch (err) {
    afficherSortie(outRsaMot, err.message, true);
  }
}
formRsaMot.addEventListener("submit", (e) => {
  e.preventDefault();
  execRsaMot("dechiffrer");
});

const formRsaCasse = document.getElementById("form-rsa-casse");
const outRsaCasse = document.getElementById("out-rsa-casse");
formRsaCasse.addEventListener("submit", async (e) => {
  e.preventDefault();
  if (!formRsaCasse.reportValidity()) return;
  try {
    const data = await postJSON("/api/rsa/mot", {
      mode: "casser",
      chiffres: document.getElementById("rsa-casse-chiffres").value,
      n: document.getElementById("rsa-casse-n").value,
      exposant: document.getElementById("rsa-casse-e").value,
    });
    afficherSortie(
      outRsaCasse,
      `p = ${data.p}, q = ${data.q}, φ = ${data.phi}, d = ${data.d}\nMot déchiffré : ${data.mot}`,
    );
  } catch (err) {
    afficherSortie(outRsaCasse, err.message, true);
  }
});

// Brique 3B · SHA-256
const formShaTxt = document.getElementById("form-sha-txt");
const outShaTxt = document.getElementById("out-sha-txt");
formShaTxt.addEventListener("submit", async (e) => {
  e.preventDefault();
  try {
    const data = await postJSON("/api/sha256/texte", {
      texte: document.getElementById("sha-txt-input").value,
    });
    afficherSortie(outShaTxt, data.hash);
  } catch (err) {
    afficherSortie(outShaTxt, err.message, true);
  }
});

function lireFichierBase64(file) {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => {
      const bytes = new Uint8Array(reader.result);
      let binaire = "";
      for (let i = 0; i < bytes.length; i += 0x8000) {
        binaire += String.fromCharCode(...bytes.subarray(i, i + 0x8000));
      }
      resolve(btoa(binaire));
    };
    reader.onerror = () => reject(new Error("Lecture du fichier impossible."));
    reader.readAsArrayBuffer(file);
  });
}

const formShaFile = document.getElementById("form-sha-file");
const outShaFile = document.getElementById("out-sha-file");
formShaFile.addEventListener("submit", async (e) => {
  e.preventDefault();
  const f1 = document.getElementById("sha-file-1").files[0];
  const f2 = document.getElementById("sha-file-2").files[0];
  if (!f1) {
    formShaFile.reportValidity();
    return;
  }
  try {
    const b1 = await lireFichierBase64(f1);
    const payload = { mode: f2 ? "comparer" : "hash", fichier1_b64: b1 };
    if (f2) payload.fichier2_b64 = await lireFichierBase64(f2);
    const data = await postJSON("/api/sha256/fichiers", payload);
    if (f2) {
      afficherSortie(
        outShaFile,
        `Fichier 1 (${f1.name}) : ${data.hash1}\nFichier 2 (${f2.name}) : ${data.hash2}\nVerdict : ${data.identiques ? "Identiques" : "Modifiés"}`,
      );
    } else {
      afficherSortie(outShaFile, `${f1.name} : ${data.hash1}`);
    }
  } catch (err) {
    afficherSortie(outShaFile, err.message, true);
  }
});

const formShaBrute = document.getElementById("form-sha-brute");
const outShaBrute = document.getElementById("out-sha-brute");
formShaBrute.addEventListener("submit", async (e) => {
  e.preventDefault();
  if (!formShaBrute.reportValidity()) return;
  const btn = formShaBrute.querySelector('button[type="submit"]');
  btn.disabled = true;
  try {
    const data = await postJSON("/api/sha256/bruteforce", {
      empreinte: document.getElementById("sha-brute-hash").value,
    });
    afficherSortie(
      outShaBrute,
      data.mot_de_passe ? `Mot de passe trouvé : ${data.mot_de_passe}` : "Aucune correspondance (AAAA–ZZZZ).",
    );
  } catch (err) {
    afficherSortie(outShaBrute, err.message, true);
  } finally {
    btn.disabled = false;
  }
});

// Boutons secondaires d'action
document.addEventListener("click", (e) => {
  const btn = e.target.closest("[data-action]");
  if (!btn) return;
  const action = btn.dataset.action;
  const mode = btn.dataset.mode;
  if (action === "cesar") execCesar(mode);
  else if (action === "sub") execSub(mode);
  else if (action === "trans") execTrans(mode);
  else if (action === "vig") execVig(mode);
  else if (action === "rsa-num") execRsaNum(mode);
  else if (action === "rsa-mot") execRsaMot(mode);
});

// Pré-remplissage des exemples du sujet
const exemples = {
  cesar: () => {
    document.getElementById("cesar-msg").value = "BONJOUR";
    document.getElementById("cesar-k").value = "3";
  },
  sub: () => {
    document.getElementById("sub-msg").value = "ATTAQUE";
    document.getElementById("sub-cle").value = "QWERTYUIOPASDFGHJKLZXCVBNM";
  },
  trans: () => {
    document.getElementById("trans-msg").value = "RENDEZVOUSAMIDI";
    document.getElementById("trans-kw").value = "PORTE";
  },
  vig: () => {
    document.getElementById("vig-msg").value = "BONJOUR LE MONDE 2026!";
    document.getElementById("vig-cle").value = "BIO";
  },
  "vig-break": () => {
    document.getElementById("vig-break-msg").value =
      "MI GFKISQHF LST LCOVSFA UFVCNQEVMG FB RFA WONCSUOUQCOA AFLWDIZFA STB STASOBWFTZF MB CQCJVTPZABBWRCS NWRFZBF XCVZ DSWHFOSS TST XOUQSOBG";
    document.getElementById("vig-break-len").value = "";
  },
  "rsa-cles": () => {
    document.getElementById("rsa-p").value = "5";
    document.getElementById("rsa-q").value = "11";
    document.getElementById("rsa-e").value = "3";
  },
  "rsa-num": () => {
    document.getElementById("rsa-num-val").value = "9";
    document.getElementById("rsa-num-exp").value = "3";
    document.getElementById("rsa-num-n").value = "55";
  },
  "rsa-mot": () => {
    document.getElementById("rsa-mot-txt").value = "1 2 27";
    document.getElementById("rsa-mot-exp").value = "27";
    document.getElementById("rsa-mot-n").value = "55";
  },
  "rsa-casse": () => {
    document.getElementById("rsa-casse-chiffres").value = "1 2 27";
    document.getElementById("rsa-casse-n").value = "55";
    document.getElementById("rsa-casse-e").value = "3";
  },
  "sha-txt": () => {
    document.getElementById("sha-txt-input").value = "BSD";
  },
  "sha-brute": () => {
    document.getElementById("sha-brute-hash").value =
      "49d9777da612e1f4e9269fa9f93ea324a66f9dcc7722ad812de124ef3f266d93";
  },
};

document.addEventListener("click", (e) => {
  const fillBtn = e.target.closest("[data-fill]");
  if (!fillBtn) return;
  const fn = exemples[fillBtn.dataset.fill];
  if (fn) fn();
});
