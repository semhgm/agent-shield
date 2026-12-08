# ajan-kalkan (agent-shield)

AI ajanlarının tool çağrılarını, model ile tool arasına giren bir katmanda
**kodla** denetler. Kurallar prompt'a yazılmaz, YAML politikadan okunur ve
her çağrı çalışmadan önce `Shield.check()` ile kontrol edilir.

- Politikada olmayan tool varsayılan olarak engellenir.
- `deny: true` ile bir tool tamamen yasaklanır.
- `allow_paths` ile dosya erişimi belirli klasörlerle sınırlanır (`..` hilelerine karşı `realpath`).
- `allow_domains` ile e-posta alıcıları belirli domain'lerle sınırlanır (tam eşleşme).

## Kurulum

```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Kullanım

```python
from shield import Shield, ToolCall, load_policy

kalkan = Shield(load_policy("policies/ornek.yaml"))
karar = kalkan.check(ToolCall("read_file", {"path": "/tmp/rapor.txt"}))
print(karar.allowed, karar.reason)
```

## Test

```bash
python -m pytest -q
```
