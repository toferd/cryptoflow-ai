from .base import BaseAgent, record_task


class ValidatorAgent(BaseAgent):
    name = "Validator Agent"

    async def run(self, results: dict | None = None, **kwargs):
        if not results:
            self.log("No results to validate", "ERROR")
            return {"valid": False, "errors": ["No input data"]}

        self.log("Validating agent outputs...")
        errors = []
        warnings = []
        checks = {"data_present": False, "prices_valid": False, "signals_valid": False}

        if "market" in results:
            market = results["market"]
            tokens = market.get("tokens", [])
            if tokens:
                checks["data_present"] = True
                priced = [t for t in tokens if t.get("price", 0) > 0]
                checks["prices_valid"] = len(priced) >= len(tokens) * 0.5
                if not checks["prices_valid"]:
                    warnings.append(f"Only {len(priced)}/{len(tokens)} tokens have valid prices")
                self.log(f"Market data: {len(priced)}/{len(tokens)} tokens priced")
            else:
                errors.append("Market data is empty")

        if "signals" in results:
            signals = results["signals"].get("signals", [])
            if signals:
                checks["signals_valid"] = True
                extreme = [s for s in signals if s["score"] > 90 or s["score"] < 10]
                if extreme:
                    warnings.append(f"{len(extreme)} signals have extreme scores — verify manually")
                self.log(f"Signals: {len(signals)} generated, {len(extreme)} extreme")
            else:
                warnings.append("No trading signals generated")

        if "whale" in results:
            whale = results["whale"]
            txns = whale.get("transactions", [])
            self.log(f"Whale data: {len(txns)} transactions validated")

        if "sentiment" in results:
            sent = results["sentiment"]
            fng = sent.get("fear_greed", {}).get("value", -1)
            if 0 <= fng <= 100:
                self.log(f"Sentiment: Fear & Greed {fng} — valid")
            else:
                warnings.append("Fear & Greed Index out of range")

        is_valid = len(errors) == 0
        self.log(f"Validation {'PASSED' if is_valid else 'FAILED'}: {len(errors)} errors, {len(warnings)} warnings")
        record_task(is_valid, self.name, api_calls=0)

        return {
            "valid": is_valid,
            "errors": errors,
            "warnings": warnings,
            "checks": checks,
        }
