#!/usr/bin/env bash
# 建立一個中文 commit 歷史的購物車專案，並 stage 一個 bug 修正
set -eu
git init -q -b main .
git config user.name "Test User"; git config user.email "test@example.com"
mkdir -p shop
cat > shop/cart.py <<'PY'
class Cart:
    def __init__(self):
        self.items = {}

    def add(self, sku, qty):
        self.items[sku] = self.items.get(sku, 0) + qty

    def checkout(self):
        if not self.items:
            raise ValueError("購物車是空的")
        return sum(self.items.values())
PY
git add . && git commit -qm "feat(cart): 新增購物車與結帳功能"
echo "# 小商店" > README.md && git add . && git commit -qm "docs: 新增 README"
cat > shop/price.py <<'PY'
def total(prices):
    return sum(prices)
PY
git add . && git commit -qm "feat(price): 新增總價計算"
sed -i 's/return sum(prices)/return round(sum(prices), 2)/' shop/price.py
git add . && git commit -qm "fix(price): 修正浮點數造成的總價誤差"
# staged 變更：數量為 0 或負數時仍可結帳的 bug
python3 - <<'PY'
p='shop/cart.py'; s=open(p,encoding='utf-8').read()
s=s.replace("""    def add(self, sku, qty):
        self.items[sku] = self.items.get(sku, 0) + qty
""","""    def add(self, sku, qty):
        if qty <= 0:
            raise ValueError("數量必須大於 0")
        self.items[sku] = self.items.get(sku, 0) + qty
""")
s=s.replace("""        if not self.items:""","""        if not any(q > 0 for q in self.items.values()):""")
open(p,'w',encoding='utf-8').write(s)
PY
git add shop/cart.py
