from app.donnees import COLONNES, ecrire_csv, generer


def test_volume_et_taux_de_fraude():
    lignes = generer()
    assert len(lignes) == 5000
    assert sum(ligne[-1] for ligne in lignes) == 250


def test_generation_reproductible():
    assert generer() == generer()


def test_valeurs_dans_les_bornes():
    for _, appareil, pays, heure, echecs, fraude in generer():
        assert {appareil, pays, fraude} <= {0, 1}
        assert 0 <= heure <= 23
        assert 0 <= echecs <= 5


def test_ecriture_csv(tmp_path):
    chemin = tmp_path / "c.csv"
    ecrire_csv(chemin, generer(total=20))
    contenu = chemin.read_text(encoding="utf-8").splitlines()
    assert contenu[0] == ",".join(COLONNES)
    assert len(contenu) == 21
