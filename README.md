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
  text: 国民の祝日が日曜日に当たるとき、その翌日を休日にした（いわゆる「振替休日」）。
  sources:                     # 通称を示すので出典を付ける
  - title: 内閣府「国民の祝日」について（2026年12月5日閲覧）
    uri: https://www8.cao.go.jp/chosei/shukujitsu/gaiyou.html
    locator: 国民の祝日に関する法律第３条第２項に規定する休日（例）「いわゆる「振替休日」と呼ばれる休日です。」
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
4. 条文にない呼び名（通称）を一言に入れるときは、「いわゆる「振替休日」」のように「いわゆる」で通称だと示し、その呼び名を公的な資料（府省のウェブサイト、国会での説明等）が使っていることを出典に付ける。呼び名を確かめられないときは入れない。
5. 説明はPRで加え、書いた人と別の人（または別のエージェントのセッション）が、出典と正本を見て確かめてからマージする。

## 検査

[scripts/check.py](scripts/check.py) をCIで実行します。

- 各ファイルがschemaに合うこと（`reason` の出典の有無を含む）
- ファイルの置き場所が `target` と合うこと、一つのファイルに同じ種類の説明が二つないこと
- 「いわゆる」を含む一言に出典があること
- `target` の Record が[登録台帳](https://github.com/law-of-japan/loj-registry)にあり、その法令リポジトリの `history.yaml` に、指す関係（または版）があること

最後の検査は、登録台帳と `history.yaml` を直接読みます。その形が仕様に合うことは確かめず、検査器（[loj-validator](https://github.com/law-of-japan/loj-validator)）の検査に合格していることを前提とします。そのためCIでは、`check.py` の前に、登録台帳の検査（`registry`）と、説明が指す法令リポジトリの履歴の構造の検査（`historyStructure`）を実行します。

正本が不合格（終了コード1）でも未完了（終了コード3）でも、CIは失敗します。`Validate …(canonical data)` の手順で失敗したときは、説明の誤りではなく正本の側の問題なので、このリポジトリでは直さず、登録台帳または法令リポジトリで直します。正本が仕様の新しい版に移って未完了になったときは、[check.yml](.github/workflows/check.yml) の `VALIDATOR_VERSION` と `VALIDATOR_SHA256` を、対応する[リリース](https://github.com/law-of-japan/loj-validator/releases)の値（Linux x86_64）に一緒に更新します。

一言が変更の一覧と食い違わないこと、出典が説明を裏付けること、通称に「いわゆる」が付いていることは、レビューで確かめます。

```sh
pip install pyyaml jsonschema
loj-validator check <loj-registryのclone> --check registry --registration-space law-of-japan
loj-validator check <説明が指す法令リポジトリ> --category historyStructure
python scripts/check.py --registry <loj-registryのclone> --laws <法令リポジトリをRecord IDの名前で置いたディレクトリ>
```

## GitHub Actions の依存の固定

ワークフローが使う Actions は、`.github/workflows/actions.lock` に記録したコミットで実行されます（[Workflow dependency lockfiles](https://docs.github.com/en/actions/concepts/security/workflow-dependency-lockfiles)、[loj-spec#249](https://github.com/law-of-japan/loj-spec/issues/249)）。このファイルは `gh actions-lock` が生成するもので、手で編集しません。

- 準備：`gh extension install github/gh-actions-lock`
- ワークフローを加えたとき、`uses:` を変えたとき：リポジトリの根で `gh actions-lock` を実行し、ワークフローと `actions.lock` の変更を同じPRに含めます。`@v4` のような参照は、`@v4.4.0` のような完全なタグに書き換わります。
- 記録したコミットを上流の新しいコミットへ進めるとき：`gh actions-lock --relock` を実行します。
- `--accept-moved` は、記録したコミットが上流から消えた理由を確かめるまで使いません。
- PRでは、`verify-lockfile` ワークフローが `gh actions-lock --verify` で食い違いを検査します。手元では、`gh actions-lock --verify-local` でネットワークを使わずに確かめられます。
- レビューでは、`actions.lock` の差分で、加わった・変わった依存の `commit` と出所（`owner_id`・`repo_id`）が意図したものかを確かめます。lockfile は意図しない変更を防ぐもので、依存が安全であることを保証するものではありません。
