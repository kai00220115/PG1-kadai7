import csv
import os
from datetime import datetime

FILE_NAME = "kakeibo_data.csv"
HEADERS = ["date", "type", "category", "amount", "memo"]


def load_data():
  """CSVファイルからデータを読み込む"""
  if not os.path.exists(FILE_NAME):
    return []
  with open(FILE_NAME, mode="r", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    data = []
    for row in reader:
      row["amount"] = int(row["amount"])
      data.append(row)
    return data


def save_data(data):
  """データをCSVファイルに保存する"""
  with open(FILE_NAME, mode="w", encoding="utf-8", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=HEADERS)
    writer.writeheader()
    writer.writerows(data)


def add_record(data):
  """収支を1件登録する"""
  print("\n--- 新規登録 ---")
  # 日付入力（空欄なら今日の日付）
  # 【置き換えるコード】
  today = datetime.now().strftime("%Y-%m-%d")
  while True:
        date = input(f"日付 (例: {today} / 空欄で今日): ").strip() or today
        try:
            datetime.strptime(date, "%Y-%m-%d")
            break
        except ValueError:
            print("正しい日付を YYYY-MM-DD 形式で入力してください（例: 2026-12-28）。")

  # 種別選択
  while True:
    kind = input("種別 (1: 支出, 2: 収入): ").strip()
    if kind == "1":
      record_type = "支出"
      break
    elif kind == "2":
      record_type = "収入"
      break
    print("1 か 2 を入力してください。")

  category = input("カテゴリ (例: 食費, 交通費, バイト代): ").strip() or "その他"

  # 金額入力（数字以外が入っても落ちないようにする）
  while True:
    try:
      amount = int(input("金額（円）: ").strip())
      if amount <= 0:
        print("1以上の金額を入力してください。")
        continue
      break
    except ValueError:
      print("数字のみで入力してください。")

  memo = input("メモ（任意）: ").strip()

  data.append({
      "date": date,
      "type": record_type,
      "category": category,
      "amount": amount,
      "memo": memo,
  })
  save_data(data)
  print("→ 登録して保存しました！")


def show_records(data):
  """登録データの一覧を表示する"""
  print("\n--- 一覧表示 ---")
  if not data:
    print("データがありません。")
    return
  print(f"{'No':<3} {'日付':<12} {'種別':<4} {'カテゴリ':<10} {'金額':>8}  メモ")
  print("-" * 55)
  for i, r in enumerate(data, start=1):
    print(
        f"{i:<3} {r['date']:<12} {r['type']:<4} {r['category']:<10}"
        f" {r['amount']:>7}円  {r['memo']}"
    )


def show_summary(data):
  """合計・収支バランス・カテゴリ別集計を表示する"""
  print("\n--- 集計結果 ---")
  if not data:
    print("データがありません。")
    return

  total_income = sum(r["amount"] for r in data if r["type"] == "収入")
  total_expense = sum(r["amount"] for r in data if r["type"] == "支出")
  balance = total_income - total_expense

  print(f"総収入 : {total_income:,}円")
  print(f"総支出 : {total_expense:,}円")
  print(f"残高  : {balance:,}円")

  # カテゴリ別の支出集計
  cat_totals = {}
  for r in data:
    if r["type"] == "支出":
      cat = r["category"]
      cat_totals[cat] = cat_totals.get(cat, 0) + r["amount"]

  if cat_totals:
    print("\n[カテゴリ別 支出]")
    for cat, amt in sorted(
        cat_totals.items(), key=lambda x: x[1], reverse=True
    ):
      print(f"  {cat:<10}: {amt:,}円")


def delete_record(data):
    """一覧の番号を指定してデータを1件削除する"""
    if not data:
        print("\n削除できるデータがありません。")
        return

    show_records(data)
    print("\n--- データの削除 ---")
    while True:
        choice = input("削除する No を入力（0でキャンセル）: ").strip()
        if choice == "0":
            print("キャンセルしました。")
            return
        try:
            num = int(choice)
            if 1 <= num <= len(data):
                target = data[num - 1]
                print(f"削除対象: {target['date']} / {target['type']} / {target['category']} / {target['amount']}円 / {target['memo']}")
                confirm = input("本当に削除しますか？ (y/n): ").strip().lower()
                if confirm == "y":
                    data.pop(num - 1)
                    save_data(data)
                    print("→ 削除して保存しました！")
                else:
                    print("キャンセルしました。")
                return
            else:
                print(f"1〜{len(data)} の番号を入力してください。")
        except ValueError:
            print("数字で入力してください。")


def search_records(data):
    """月またはキーワードでデータを絞り込んで表示する"""
    if not data:
        print("\nデータがありません。")
        return

    print("\n--- 検索・絞り込み ---")
    print("1: 年月で絞り込む (例: 2026-12)")
    print("2: キーワードで検索 (カテゴリ・メモ)")
    mode = input("番号を選んでください: ").strip()

    if mode == "1":
        ym = input("年月を入力 (例: 2026-12): ").strip()
        filtered = [r for r in data if r["date"].startswith(ym)]
    elif mode == "2":
        keyword = input("キーワードを入力: ").strip()
        filtered = [
            r for r in data
            if keyword in r["category"] or keyword in r["memo"]
        ]
    else:
        print("1 か 2 を入力してください。")
        return

    print(f"\n→ {len(filtered)} 件見つかりました。")
    show_records(filtered)


def main():
    data = load_data()
    while True:
        print("\n=== 家計簿・お小遣い帳ツール ===")
        print("1: 収支を登録する")
        print("2: 一覧を見る")
        print("3: 集計を見る")
        print("4: データを削除する")
        print("5: 検索・絞り込み")
        print("0: 終了")
        choice = input("番号を選んでください: ").strip()

        if choice == "1":
            add_record(data)
        elif choice == "2":
            show_records(data)
        elif choice == "3":
            show_summary(data)
        elif choice == "4":
            delete_record(data)
        elif choice == "5":
            search_records(data)
        elif choice == "0":
            print("終了します。お疲れさまでした！")
            break
        else:
            print("0〜5の番号を入力してください。")

if __name__ == "__main__":
  main()