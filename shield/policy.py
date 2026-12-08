"""YAML politika dosyasını okur."""
import yaml


def load_policy(path: str) -> dict:
    """Politika dosyasını okur ve doğrular.

    Neden böyle: safe_load keyfi Python nesnesi oluşturmaz (yaml.load bunu
    yapabilir); "tools" kontrolü bozuk bir politikanın sessizce "her şey
    engelli" ya da hatalı çalışması yerine hemen fark edilmesini sağlar.
    """
    with open(path, encoding="utf-8") as f:
        data = yaml.safe_load(f)
    if not isinstance(data, dict) or "tools" not in data:
        raise ValueError(f"Politika dosyasında 'tools' anahtarı yok: {path}")
    return data
