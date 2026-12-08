# Sopappen

Webbapp (GitHub Pages, mappen `docs/`) som visar nästa sophämtning och
skickar en push-notis kl 19 kvällen före. Schemat hämtas dagligen från
Stockholm Vatten och Avfall av `push.py` via GitHub Actions.

Enda hemligheten är `VAPID_PRIVATE_KEY`. Adress och prenumerationer ligger krypterade i `private.enc` (uppdateras med `seal.py`).
Testnotis: Actions > Sopnotis > Run workflow med force = 1.
