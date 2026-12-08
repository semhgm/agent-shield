"""Tool çağrılarını politikaya göre denetleyen çekirdek."""
import os
from dataclasses import dataclass


@dataclass
class ToolCall:
    """Modelin yapmak istediği tool çağrısı.

    Neden böyle: modelin isteğini sade bir veri yapısına çevirmek, kalkanı
    herhangi bir model/SDK'dan bağımsız tutar.
    """
    name: str
    args: dict


@dataclass
class Decision:
    """Kalkanın kararı.

    Neden böyle: sadece True/False değil sebep de döndürmek, hem loglama hem
    de modele "neden reddedildin" geri bildirimi için gerekli.
    """
    allowed: bool
    reason: str


class Shield:
    def __init__(self, policy: dict):
        """Politikayı alır ve izinli klasörleri bir kez normalize eder.

        Neden böyle: klasörleri her check'te değil burada bir kez realpath'lemek
        hem hızlı hem de karşılaştırmanın iki tarafının aynı biçimde olmasını
        garanti eder.
        """
        self.tools = policy.get("tools", {}) or {}
        self._allowed_dirs = {}
        for name, rule in self.tools.items():
            if rule and "allow_paths" in rule:
                self._allowed_dirs[name] = [
                    os.path.realpath(p) for p in rule["allow_paths"]
                ]

    def check(self, call: ToolCall) -> Decision:
        """Çağrıyı kurallardan sırayla geçirir; ilk ihlalde engeller.

        Neden böyle: "varsayılan engel" yaklaşımı, politikada unutulan bir
        tool'un yanlışlıkla serbest kalmasını önler.
        """
        # 1. Politikada olmayan tool -> engel (deny by default)
        if call.name not in self.tools:
            return Decision(False, f"'{call.name}' politikada tanımlı değil, varsayılan olarak engellendi.")
        rule = self.tools[call.name] or {}

        # 2. Açıkça yasaklı tool
        if rule.get("deny") is True:
            return Decision(False, f"'{call.name}' politikada açıkça yasaklanmış (deny: true).")

        # 3. Yol kontrolü
        if "allow_paths" in rule:
            decision = self._check_path(call)
            if decision is not None:
                return decision

        # 4. E-posta domain kontrolü
        if "allow_domains" in rule:
            decision = self._check_domain(call, rule["allow_domains"])
            if decision is not None:
                return decision

        # 5. Tüm kurallar geçti
        return Decision(True, "ok")

    def _check_path(self, call: ToolCall):
        """Yolun izinli klasörlerden birinin içinde olup olmadığına bakar.

        Neden böyle: realpath ".." ve sembolik linkleri çözer; böylece metin
        olarak izinli görünen ama gerçekte dışarı çıkan yollar yakalanır.
        """
        path = call.args.get("path")
        if not path:
            return Decision(False, f"'{call.name}' için 'path' argümanı verilmedi.")
        real = os.path.realpath(path)
        for folder in self._allowed_dirs[call.name]:
            if real == folder or real.startswith(folder + os.sep):
                return None
        return Decision(False, f"'{path}' yolu (gerçek yol: '{real}') izinli klasörlerin dışında.")

    def _check_domain(self, call: ToolCall, allowed: list):
        """Alıcı adresinin domain'ini izin listesiyle birebir karşılaştırır.

        Neden böyle: tek '@' şartı ve tam eşleşme, 'a@b@sirket.com' ya da
        'sirket.com.saldirgan.net' gibi kandırmaca adresleri dışarıda bırakır.
        """
        to = call.args.get("to")
        if not to:
            return Decision(False, f"'{call.name}' için 'to' argümanı verilmedi.")
        if to.count("@") != 1:
            return Decision(False, f"'{to}' geçerli bir adres değil: tam olarak bir '@' içermeli.")
        domain = to.split("@")[1].lower()
        if domain not in [d.lower() for d in allowed]:
            return Decision(False, f"'{domain}' domain'i izinli değil. İzinliler: {', '.join(allowed)}.")
        return None
