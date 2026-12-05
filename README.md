# loj-notes

LoJ（Law of Japan）の正本の改正（関係）や版について、LoJとして書く説明を置く編集の層です。正本ではありません。閲覧サイトでは「LoJによる要約」として、法令の本文と区別して表示します。

正本は「原典で確かめた事実の記録」で、要約や解釈を含めません。何が変わったかの一覧は正本から機械で作ります。ここには、その一覧だけでは一般の人に伝わらない改正の一言と、改正の理由を、出典付きで置きます。

## 形

一つのファイルに、一つの改正（または版）についての説明を置きます。置き場所は `notes/<Record ID>/<関係のID または revision_id>.yaml` です。形は [schema/note.schema.json](schema/note.schema.json) で定めます。

```yaml
target:
  record: 19480720-law-178     # 正本のRecord ID
  relation: rel-s48-10         # 説明する関係（改正）。版なら revision
notes:
- kind: headline               # 一言
  text: 国民の祝日が日曜日に当たるとき、その翌日を休日にした（振替休日）。
- kind: reason                 # なぜ変わったか
  text: 提案者は、…と説明した。
  sources:
  - title: 第71回国会 参議院 文教委員会 第3号（昭和48年4月5日） 衆議院議員 三原朝雄 提案理由の説明
    uri: https://kokkai.ndl.go.jp/txt/107115077X00319730405/167
    locator: 発言167
```

## 書くときの決まり

1. 「なぜ」（`reason`）には出典を付ける。第一の出典は、国会での提案理由の説明（国立国会図書館の日本法令索引の審議経過から、国会会議録検索システムへたどる）。
2. 一言（`headline`）は、正本から機械で作る変更の一覧と食い違わない。一覧にない変更を言わない。一覧にない内容を書くときは出典を付ける。
3. 提案理由は「提案者の説明」として書き、LoJの評価を加えない。法的な解釈や当てはめ（「この場合どうなるか」）は書かない。
4. 説明はPRで加え、書いた人と別の人（または別のエージェントのセッション）が、出典と正本を見て確かめてからマージする。

## 検査

[scripts/check.py](scripts/check.py) をCIで実行します。

- 各ファイルがschemaに合うこと（`reason` の出典の有無を含む）
- ファイルの置き場所が `target` と合うこと、一つのファイルに同じ種類の説明が二つないこと
- `target` の Record が[登録台帳](https://github.com/law-of-japan/loj-registry)にあり、その法令リポジトリの `history.yaml` に、指す関係（または版）があること

一言が変更の一覧と食い違わないこと、出典が説明を裏付けることは、レビューで確かめます。

```sh
pip install pyyaml jsonschema
python scripts/check.py --registry <loj-registryのclone> --laws <法令リポジトリをRecord IDの名前で置いたディレクトリ>
```
