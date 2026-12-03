from zkdesk import i18n


def test_default_ar_and_passthrough_unknown():
    assert i18n.T("نص غير مُترجم بعد") == "نص غير مُترجم بعد"


def test_en_translation(monkeypatch):
    assert i18n.T("الموظفون", lang="en") == "Employees"
    assert i18n.T("الموظفون", lang="ar") == "الموظفون"


def test_set_and_get_lang(tmp_path, monkeypatch):
    monkeypatch.setattr(i18n, "_PATH", str(tmp_path / "lang.txt"))
    assert i18n.get_lang() == "ar"
    i18n.set_lang("en")
    assert i18n.get_lang() == "en"
    i18n.set_lang("xx")
    assert i18n.get_lang() == "ar"
