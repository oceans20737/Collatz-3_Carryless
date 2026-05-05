# **Shiftless & Carryless Collatz-3 Model**
**Extraction of the Ternary Gasket and Emergent Chaos via Redundant Ternary Representation**

Hiroshi Harada — May 5, 2026

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Document: CC BY 4.0](https://img.shields.io/badge/License-CC%20BY%204.0-lightgrey.svg)](https://creativecommons.org/licenses/by/4.0/)

本リポジトリは、3進コラッツ写像（3-adic Collatz / **Collatz-3** ）における複雑な軌道（カオス）がどのように創発するのかを、 **「秩序（Order） × ノイズ（Noise） × キャリー雪崩（Carry Avalanche）」** という三要素の干渉として解き明かす研究プロジェクトです。

---

## 📘 **概要 (Overview)**

3進コラッツ写像の解析を困難にしている主因は次の 2 点です。

- **右シフト（÷3）による非線形な情報消失**  
- **3進加算に固有の強烈なキャリー伝播**

これらを分離・抽出するため、本研究では以下の 3 つの抽象化モデルを導入しました。

1. **Shiftless Model**  
   右シフトを排除し、全トリット情報を保持するモデル。

2. **Redundant Ternary (RT) Representation**  
   多項式 $P(x)$ による冗長3進表現。  
   キャリーを即時処理せず「遅延キャリー」として係数に保持する。

3. **Carryless Model**  
   係数を GF(3) に射影し、キャリーを完全に排除した純粋な代数モデル。

これらのモデルにより、従来の整数演算ではキャリーによって隠されていた **純粋な 3進シェルピンスキー・ガスケット** を抽出し、3進ダイナミクスにおけるカオスの起源を視覚的・代数的に説明します。

---

## 🔍 **主要な知見 (Key Findings)**

### **1. 2進と3進の世界観の逆転**
- **2進コラッツ**  
  秩序（Rule 90）が強く、ノイズは“秩序の上に浮かぶ”。

- **3進コラッツ**  
  ノイズとキャリー雪崩が強く、秩序は“ノイズの下に沈む”。

この逆転が、Collatz-3 の複雑さの本質です。

---

### **2. カオスの解剖：秩序 × ノイズ × キャリー**
Collatz-3 の複雑さは次の三要素の干渉として理解できます。

- **秩序（Order）**  
  幾何学的膨張 $(x+1)$ が生成するフラクタル構造（3進ガスケット）

- **ノイズ（Noise）**  
  非ゼロトリット（NZT）による  
  「+1（雪崩起爆）」と「-1（静的消去）」の非対称ノイズ

- **キャリー雪崩（Carry Avalanche）**  
  3進加算の非対称キャリーが上位桁へ連鎖し、構造を破壊する

---

## 📁 **リポジトリ構成 (Repository Contents)**

### 📄 **ドキュメント (Documents)**
- `TITLE_EN.pdf`  
  本研究のタイトルページ（英語版）
- `REPORT_JP.pdf` / `REPORT_EN.pdf`  
  本研究の理論的背景・可視化結果・結論をまとめたレポート。

---

### 💻 **ソースコード (Source Code)**

本研究の理論を検証・可視化するための Python スクリプト群です。

#### **`code_01.py` — Shiftless モデルの基礎検証**  
標準 Collatz-3 の非3倍数サブシーケンスと Shiftless モデルが NZT 正規化の下で数学的に等価であることを確認。

#### **`code_02.py` — RT 多項式表現の等価性検証**  
Shiftless の整数演算が、冗長3進多項式 $P(x)$ に $x = 3$ を代入した値と完全一致することを示す。

#### **`code_03.py` — 標準 $4^n$ vs Carryless $(x+1)^n$**  
キャリーがフラクタルを破壊する様子と、GF(3) 上で完全な 3進ガスケットが出現する様子を比較描画。

#### **`code_04_3adic.py` — カオスの創発の可視化（Seed 1 & 28）**  
Shiftless（ノイズ＋キャリー）と Carryless（ノイズのみ）を比較し、カオスが「秩序 × ノイズ × キャリー」の干渉から生まれる瞬間を可視化。

---

## 🧩 **実行環境 (Requirements)**

```bash
pip install numpy matplotlib
```

---

## 📜 **License**
- Research Document: CC BY 4.0  
- Source Code: MIT License  
© 2026 Hiroshi Harada

---
