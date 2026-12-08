from classiques import position, lettre, valider_message

def est_premier(n: int) -> bool:
    """Teste si n est premier : on essaie tous les diviseurs d de 2 à racine de n."""
    if n < 2:
        return False
    d = 2
    while d * d <= n:           # inutile d'aller au-delà de la racine carrée de n
        if n % d == 0:
            return False        # un diviseur trouvé : n n'est pas premier
        d += 1
    return True


def lire_nombres(texte: str) -> list:
    """'128 7482, 8673' -> [128, 7482, 8673] (espaces ou virgules comme séparateurs)."""
    nombres = []
    for morceau in texte.replace(",", " ").split():   # on remplace les virgules par des espaces
        if not morceau.isdigit():                      # refuse les lettres, les négatifs, les décimaux
            raise ValueError(f"{morceau!r} n'est pas un nombre entier positif.")
        nombres.append(int(morceau))
    if len(nombres) == 0:
        raise ValueError("Aucun nombre à traiter.")
    return nombres


# ------------------------------------------------------------ les clés
def verifier_e(e: int, phi: int) -> None:
    """Aucun nombre de 2 à e ne doit diviser à la fois e et phi.

    C'est la condition pour que e ait un inverse modulo phi (donc pour que d existe).
    """
    if e < 2:
        raise ValueError("e doit être au moins 2.")
    for k in range(2, e + 1):
        if e % k == 0 and phi % k == 0:    # k divise e ET phi : diviseur commun
            raise ValueError(f"e = {e} et φ = {phi} ont le diviseur commun {k} : choisir un autre e.")


def trouver_d(e: int, phi: int) -> int:
    """Essaie d = 1, 2, 3... jusqu'à (e × d) mod φ = 1 (d est l'inverse de e modulo φ)."""
    for d in range(1, phi):
        if (e * d) % phi == 1:
            return d
    raise ValueError("Aucun d trouvé pour ces valeurs.")


def generer_cles(p: int, q: int, e: int):
    """À partir de p, q et e, calcule n, φ et d. Retourne (n, phi, d)."""
    if not est_premier(p) or not est_premier(q):
        raise ValueError("p et q doivent être des nombres premiers.")
    if p == q:
        raise ValueError("p et q doivent être différents.")
    n = p * q
    if n <= 25:                             # une lettre vaut jusqu'à 25 : il faut n > 25
        raise ValueError(f"Il faut n > 25 (ici n = {n}).")
    phi = (p - 1) * (q - 1)
    verifier_e(e, phi)
    return n, phi, trouver_d(e, phi)


# ------------------------------------------------- chiffrer / déchiffrer
def puissance_mod(m: int, e: int, n: int) -> int:
    """m^e mod n : r = 1, puis e fois r = (r × m) mod n.

    On fait le modulo à chaque étape pour que r reste petit (toujours < n).
    Un peu lent si e est grand, mais suffisant pour le RSA jouet.
    """
    r = 1
    for _ in range(e):
        r = (r * m) % n
    return r


def chiffrer_nombre(m: int, n: int, e: int) -> int:
    """c = m^e mod n (avec la clé publique)."""
    return puissance_mod(m, e, n)


def dechiffrer_nombre(c: int, n: int, d: int) -> int:
    """m = c^d mod n (avec la clé privée)."""
    return puissance_mod(c, d, n)


def chiffrer_mot(mot: str, n: int, e: int) -> list:
    """Une lettre -> un nombre : un mot de 8 lettres donne 8 nombres."""
    valider_message(mot)                    # seulement des majuscules A-Z
    if n <= 25:
        raise ValueError("Il faut n > 25.")
    return [chiffrer_nombre(position(c), n, e) for c in mot]   # position : A = 0 ... Z = 25


def nombres_vers_mot(nombres: list) -> str:
    """Transforme des rangs (0 à 25) en lettres."""
    mot = ""
    for m in nombres:
        if not 0 <= m <= 25:
            # un nombre hors de 0-25 n'est pas une lettre : la clé est sûrement mauvaise
            raise ValueError(f"Le nombre {m} n'est pas une lettre (0 à 25) : mauvaise clé ?")
        mot += lettre(m)
    return mot


def dechiffrer_mot(chiffres: list, n: int, d: int) -> str:
    """Déchiffre chaque nombre avec d, puis le reconvertit en lettre."""
    return nombres_vers_mot([dechiffrer_nombre(c, n, d) for c in chiffres])


# ------------------------------------------------------------ casser RSA
def trouver_facteurs(n: int):
    """Essaie les diviseurs 2, 3, 4... : retourne (p, q) avec p × q = n."""
    p = 2
    while p * p <= n:
        if n % p == 0:
            return p, n // p                # premier diviseur trouvé, q = n / p
        p += 1
    raise ValueError(f"{n} n'a pas de diviseur : il est premier, RSA ne s'applique pas.")


def casser_rsa(n: int, e: int, chiffres: list):
    """Casse RSA à partir de la clé publique (n, e) seule. Retourne (p, q, phi, d, mot).

    1. on factorise n pour trouver p et q ;  2. on calcule φ ;
    3. on retrouve d comme pour la création des clés ;  4. on déchiffre.
    Cela ne marche que parce que n est petit : un vrai RSA a un n beaucoup trop grand à factoriser.
    """
    p, q = trouver_facteurs(n)
    phi = (p - 1) * (q - 1)
    verifier_e(e, phi)
    d = trouver_d(e, phi)
    return p, q, phi, d, dechiffrer_mot(chiffres, n, d)
