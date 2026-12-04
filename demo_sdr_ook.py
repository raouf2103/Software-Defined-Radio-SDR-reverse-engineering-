# -*- coding: utf-8 -*-
"""
Simulation SDR pas à pas : retrouver le message d'une télécommande radio (OOK).

Il faut :  numpy et matplotlib      ->  pip install numpy matplotlib
On lance : python demo_sdr_pas_a_pas.py
Résultat : des textes dans le terminal + des images dans le dossier "figures"
"""
import os
os.environ["MPLBACKEND"] = "Agg"      # on enregistre les images (pas de fenêtre)
os.makedirs("figures", exist_ok=True)

NAVY, TEAL, ORANGE, GREEN, GRAY = "#0B1D3A", "#0E8FA3", "#F5A623", "#2E8B57", "#5B6B7B"

# ========== ÉTAPE 0 : préparer les outils ==========
import numpy as np
import matplotlib.pyplot as plt
# --- affichage et dessin ---
plt.rcParams.update({"font.size": 15, "axes.spines.top": False, "axes.spines.right": False})

def couleur(i):                       # orange = début, bleu = adresse, vert = commande
    return ORANGE if i < 4 else (TEAL if i < 24 else GREEN)

def cases(ax, texte, y=0.0, h=0.8):
    for i, b in enumerate(texte):
        ax.add_patch(plt.Rectangle((i, y), 0.9, h, color=couleur(i)))
        ax.text(i + 0.45, y + h / 2, b, ha="center", va="center", color="white", fontsize=17, fontweight="bold")

# ========== ÉTAPE 1 : créer le message ==========
adresse  = "10110010110011100101"
commande = "0001"
trame = "1010" + adresse + commande
# --- affichage et dessin ---
print("ÉTAPE 1 | message  :", trame[:4], trame[4:24], trame[24:])
fig, ax = plt.subplots(figsize=(10, 2.6))
cases(ax, trame, y=0.6)
for x0, x1, nom, c in [(0, 4, "Début", ORANGE), (4, 24, "Adresse (20 bits)", TEAL), (24, 28, "Commande", GREEN)]:
    ax.plot([x0, x1 - 0.1], [0.4, 0.4], color=c, lw=3)
    ax.text((x0 + x1) / 2 - 0.05, 0.1, nom, ha="center", va="center", color=c, fontweight="bold")
ax.set_xlim(-0.2, 28.1); ax.set_ylim(-0.1, 1.5); ax.axis("off")
fig.savefig("figures/fig1_message.png", dpi=200, bbox_inches="tight", facecolor="white")

# ========== ÉTAPE 2 : fabriquer le signal ==========
fs  = 250_000    # mesures par seconde
spb = 125        # mesures par bit
bits = [int(b) for b in trame]
silence = np.zeros(6 * spb)
forme = np.concatenate(
    [silence, np.repeat(bits, spb), silence])
t = np.arange(len(forme)) / fs
onde = np.exp(2j * np.pi * 20_000 * t)
signal = forme * onde
# --- affichage et dessin ---
print("ÉTAPE 2 | mesures  :", len(t), "(un bit =", spb, "mesures)")
a, b = 5 * spb, 15 * spb
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 4.6), sharex=True, gridspec_kw={"height_ratios": [1, 2]})
ax1.step(t[a:b] * 1e3, forme[a:b], color=NAVY, lw=2.5, where="post"); ax1.set_yticks([0, 1])
ax1.set_title("Ce qu'on veut envoyer : 1 = onde, 0 = silence", loc="left", fontweight="bold", fontsize=14)
ax2.plot(t[a:b] * 1e3, signal.real[a:b], color=TEAL, lw=1.2)
ax2.set_title("Le signal radio obtenu", loc="left", fontweight="bold", fontsize=14); ax2.set_xlabel("Temps (ms)")
fig.tight_layout(); fig.savefig("figures/fig2_signal.png", dpi=200, facecolor="white")

# ========== ÉTAPE 3 : ajouter du bruit ==========
rng = np.random.default_rng(1)
n = len(t)
bruit = 0.12 * (rng.standard_normal(n)
        + 1j * rng.standard_normal(n))
recu = signal + bruit
# --- affichage et dessin ---
print("ÉTAPE 3 | bruit ajouté : niveau 0,12")
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 4.6), sharex=True)
ax1.plot(t[a:b] * 1e3, signal.real[a:b], color=TEAL, lw=1.2); ax1.set_title("Avant : signal propre", loc="left", fontweight="bold", fontsize=14)
ax2.plot(t[a:b] * 1e3, recu.real[a:b], color=ORANGE, lw=1.0); ax2.set_title("Après : ce que le SDR « entend » (avec bruit)", loc="left", fontweight="bold", fontsize=14)
ax2.set_xlabel("Temps (ms)"); fig.tight_layout(); fig.savefig("figures/fig3_bruit.png", dpi=200, facecolor="white")

# ========== ÉTAPE 4 : trouver la fréquence ==========
fen = recu * np.hanning(len(recu))
spectre = np.fft.fftshift(np.fft.fft(fen))
freq = np.fft.fftshift(
    np.fft.fftfreq(len(recu), 1 / fs))
force = 20 * np.log10(np.abs(spectre) + 1e-9)
f_pic = freq[np.argmax(force)]
# --- affichage et dessin ---
print(f"ÉTAPE 4 | fréquence trouvée : {f_pic/1e3:.1f} kHz")
fig, ax = plt.subplots(figsize=(10, 4.2))
ax.plot(freq / 1e3, force, color=TEAL, lw=0.9)
ax.axvline(f_pic / 1e3, color="#D9534F", ls="--", lw=2)
ax.annotate("Pic à %.0f kHz\n= l'onde est ici !" % (f_pic / 1e3), xy=(f_pic / 1e3, force.max()), xytext=(45, force.max() - 8),
            arrowprops=dict(arrowstyle="->", color="#D9534F", lw=2), color="#D9534F", fontweight="bold", fontsize=15)
ax.set_xlabel("Fréquence (kHz)"); ax.set_ylabel("Force (dB)")
fig.tight_layout(); fig.savefig("figures/fig4_spectre.png", dpi=200, facecolor="white")

# ========== ÉTAPE 5 : suivre l'enveloppe ==========
env = np.abs(recu)
env = np.convolve(env, np.ones(15) / 15,
                  mode="same")
seuil = (env.max() + env.min()) / 2
# --- affichage et dessin ---
print(f"ÉTAPE 5 | seuil de décision : {seuil:.2f}")
fig, ax = plt.subplots(figsize=(10, 4.2))
ax.plot(t * 1e3, env, color=TEAL, lw=1.8)
ax.axhline(seuil, color="#D9534F", ls="--", lw=2)
ax.text(0.3, seuil + 0.05, "seuil", color="#D9534F", fontweight="bold")
ax.text(19.6, env.max() - 0.02, "au-dessus = 1", color=GREEN, fontweight="bold", ha="right", fontsize=14)
ax.text(19.6, env.min() + 0.2, "en dessous = 0", color=GRAY, fontweight="bold", ha="right", fontsize=14)
ax.set_xlabel("Temps (ms)"); ax.set_ylabel("Taille de l'onde")
fig.tight_layout(); fig.savefig("figures/fig5_enveloppe.png", dpi=200, facecolor="white")

# ========== ÉTAPE 6 : lire les bits ==========
debut = np.where(env > seuil)[0][0]
milieux = debut + spb // 2 \
    + np.arange(len(trame)) * spb
lus = "".join("1" if env[m] > seuil
              else "0" for m in milieux)
# --- affichage et dessin ---
print("ÉTAPE 6 | bits lus :", lus)
fig, ax = plt.subplots(figsize=(10, 4.2))
ax.plot(t * 1e3, env, color=TEAL, lw=1.4)
ax.axhline(seuil, color="#D9534F", ls="--", lw=1.5)
for k, m in enumerate(milieux):
    ax.plot(t[m] * 1e3, env[m], "o", color=couleur(k), ms=9)
    ax.text(t[m] * 1e3, env.max() + 0.12, lus[k], ha="center", color=couleur(k), fontweight="bold", fontsize=13)
ax.set_ylim(0, env.max() + 0.35); ax.set_xlim(2.4, 17.4)
ax.set_xlabel("Temps (ms)"); ax.set_ylabel("Taille de l'onde")
fig.tight_layout(); fig.savefig("figures/fig6_bits.png", dpi=200, facecolor="white")

# ========== ÉTAPE 7 : reconstruire la trame ==========
debut_msg = lus[:4]
adresse_lue = lus[4:24]
commande_lue = lus[24:]
print("Vérification :", lus == trame)
# --- affichage et dessin ---
print("ÉTAPE 7 | début    :", debut_msg)
print("ÉTAPE 7 | adresse  :", adresse_lue)
print("ÉTAPE 7 | commande :", commande_lue)
fig, ax = plt.subplots(figsize=(10, 3.0))
ax.text(-0.2, 1.75, "Message envoyé", fontweight="bold", color=NAVY, fontsize=14)
cases(ax, trame, y=0.95, h=0.7)
ax.text(-0.2, 0.55, "Message retrouvé", fontweight="bold", color=NAVY, fontsize=14)
cases(ax, lus, y=-0.25, h=0.7)
ax.set_xlim(-0.3, 28.1); ax.set_ylim(-0.4, 2.1); ax.axis("off")
fig.savefig("figures/fig7_trame.png", dpi=200, bbox_inches="tight", facecolor="white")
