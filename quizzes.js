// SRE Daily Study - 問題データ
// このファイルは data/days/*.json から scripts/build_quizzes.py が作る。手で編集しない。
// day: 通算日数 / date: 出題日 / theme / intro: ミニ解説 / diagram: 図（SVG）/ questions: q, choices, answer(0始まり), why
const QUIZZES = [
  {
    "day": 1,
    "date": "2026-12-09",
    "theme": "Linux基礎：プロセスとメモリ",
    "intro": "障害対応の第一歩は「いま何が起きているか」をOSの言葉で読むこと。プロセスは実行中のプログラム、メモリはその作業机。topやpsで見る数字の意味が分かると、CPU不足なのかメモリ不足なのか、推測ではなく観測で切り分けられる。",
    "diagram": "<svg viewBox=\"0 0 680 300\" xmlns=\"http://www.w3.org/2000/svg\" role=\"img\" aria-label=\"プロセス状態遷移とメモリ配置\" font-family=\"-apple-system,Hiragino Sans,Noto Sans JP,sans-serif\"><defs><marker id=\"ah\" markerWidth=\"8\" markerHeight=\"8\" refX=\"7\" refY=\"3\" orient=\"auto\"><path d=\"M0,0 L7,3 L0,6 Z\" fill=\"#a1a1aa\"/></marker></defs>\n<text x=\"170\" y=\"24\" fill=\"#f2f2f3\" font-size=\"13\" font-weight=\"700\" text-anchor=\"middle\">プロセスの状態遷移</text>\n<rect x=\"110\" y=\"44\" width=\"120\" height=\"44\" fill=\"#1d1d21\" stroke=\"#2a2a2e\" rx=\"8\"/><text x=\"170\" y=\"64\" fill=\"#f2f2f3\" font-size=\"13\" font-weight=\"700\" text-anchor=\"middle\">実行中 R</text><text x=\"170\" y=\"80\" fill=\"#a1a1aa\" font-size=\"11\" text-anchor=\"middle\">CPUを使っている</text>\n<rect x=\"110\" y=\"128\" width=\"120\" height=\"44\" fill=\"#1d1d21\" stroke=\"#2a2a2e\" rx=\"8\"/><text x=\"170\" y=\"148\" fill=\"#f2f2f3\" font-size=\"13\" font-weight=\"700\" text-anchor=\"middle\">実行可能 R</text><text x=\"170\" y=\"164\" fill=\"#a1a1aa\" font-size=\"11\" text-anchor=\"middle\">CPUの空き待ち</text>\n<rect x=\"10\" y=\"216\" width=\"110\" height=\"44\" fill=\"#1d1d21\" stroke=\"#2a2a2e\" rx=\"8\"/><text x=\"65\" y=\"236\" fill=\"#f2f2f3\" font-size=\"13\" font-weight=\"700\" text-anchor=\"middle\">スリープ S</text><text x=\"65\" y=\"252\" fill=\"#a1a1aa\" font-size=\"11\" text-anchor=\"middle\">イベント待ち</text>\n<rect x=\"140\" y=\"216\" width=\"110\" height=\"44\" fill=\"#1d1d21\" stroke=\"#2a2a2e\" rx=\"8\"/><text x=\"195\" y=\"236\" fill=\"#f2f2f3\" font-size=\"13\" font-weight=\"700\" text-anchor=\"middle\">ディスク待ち D</text><text x=\"195\" y=\"252\" fill=\"#a1a1aa\" font-size=\"11\" text-anchor=\"middle\">I/O完了待ち</text>\n<rect x=\"270\" y=\"216\" width=\"90\" height=\"44\" fill=\"#2a1215\" stroke=\"#e5484d\" rx=\"8\"/><text x=\"315\" y=\"236\" fill=\"#e5484d\" font-size=\"13\" font-weight=\"700\" text-anchor=\"middle\">ゾンビ Z</text><text x=\"315\" y=\"252\" fill=\"#a1a1aa\" font-size=\"11\" text-anchor=\"middle\">終了・未回収</text>\n<path d=\"M170,88 L170,124\" stroke=\"#a1a1aa\" stroke-width=\"1.5\" fill=\"none\" marker-end=\"url(#ah)\"/>\n<path d=\"M140,172 C110,190 90,200 75,212\" stroke=\"#a1a1aa\" stroke-width=\"1.5\" fill=\"none\" marker-end=\"url(#ah)\"/>\n<path d=\"M185,172 C195,190 195,200 195,212\" stroke=\"#a1a1aa\" stroke-width=\"1.5\" fill=\"none\" marker-end=\"url(#ah)\"/>\n<path d=\"M230,150 C290,170 310,190 313,212\" stroke=\"#a1a1aa\" stroke-width=\"1.5\" fill=\"none\" marker-end=\"url(#ah)\"/>\n<text x=\"500\" y=\"24\" fill=\"#f2f2f3\" font-size=\"13\" font-weight=\"700\" text-anchor=\"middle\">メモリの見え方（free）</text>\n<rect x=\"400\" y=\"44\" width=\"200\" height=\"34\" fill=\"#1d1d21\" stroke=\"#2a2a2e\"/><text x=\"500\" y=\"66\" fill=\"#a1a1aa\" font-size=\"11\" text-anchor=\"middle\">カーネル / アプリ使用中</text>\n<rect x=\"400\" y=\"78\" width=\"200\" height=\"34\" fill=\"#233026\" stroke=\"#46a758\"/><text x=\"500\" y=\"100\" fill=\"#46a758\" font-size=\"11\" text-anchor=\"middle\">ページキャッシュ（必要なら解放）</text>\n<rect x=\"400\" y=\"112\" width=\"200\" height=\"34\" fill=\"#1d1d21\" stroke=\"#2a2a2e\"/><text x=\"500\" y=\"134\" fill=\"#a1a1aa\" font-size=\"11\" text-anchor=\"middle\">空き（free）ほぼ 0 でも慌てない</text>\n<path d=\"M400,180 L600,180\" stroke=\"#e5484d\" stroke-width=\"1.5\" stroke-dasharray=\"4 3\"/>\n<text x=\"500\" y=\"204\" fill=\"#e5484d\" font-size=\"12\" font-weight=\"700\" text-anchor=\"middle\">見るべきは available（利用可能量）</text>\n<text x=\"500\" y=\"226\" fill=\"#a1a1aa\" font-size=\"11\" text-anchor=\"middle\">available が枯渇して初めて本当のメモリ不足</text>\n<text x=\"500\" y=\"246\" fill=\"#a1a1aa\" font-size=\"11\" text-anchor=\"middle\">枯渇すると OOM Killer が oom_score の</text>\n<text x=\"500\" y=\"262\" fill=\"#a1a1aa\" font-size=\"11\" text-anchor=\"middle\">高いプロセスから強制終了する</text>\n</svg>",
    "questions": [
      {
        "q": "load average が「8.0」のサーバ（CPU 4コア）について正しいのは？",
        "choices": [
          "CPU使用率が800%になっている",
          "実行待ち・IO待ちのタスクが平均8個あり、4コアに対して過負荷の兆候",
          "メモリを8GB使っている",
          "プロセスが8個だけ動いている"
        ],
        "answer": 1,
        "why": "load averageは実行可能（または割り込み不可のIO待ち）タスクの平均数。コア数を大きく超え続けると処理が滞留しているサイン。"
      },
      {
        "q": "プロセスがゾンビ（Z）状態になるのはどんなとき？",
        "choices": [
          "メモリを使い切ったとき",
          "子プロセスが終了したが、親が終了ステータスを回収していないとき",
          "CPUを100%使い続けているとき",
          "ネットワーク接続が切れたとき"
        ],
        "answer": 1,
        "why": "ゾンビは終了済みだが親がwait()で回収していない子プロセス。溜まる場合は親プロセス側のバグや停止を疑う。"
      },
      {
        "q": "OOM Killer にプロセスが選ばれやすい条件は？",
        "choices": [
          "CPU使用率が高い",
          "メモリ使用量が多く、oom_score が高い",
          "起動してから最も古い",
          "ネットワーク通信量が多い"
        ],
        "answer": 1,
        "why": "メモリ枯渇時にカーネルがoom_scoreの高いプロセスから強制終了する。重要なプロセスはoom_score_adjで保護できる。"
      },
      {
        "q": "free コマンドで「空きメモリがほぼ無い」ように見えても慌てなくてよい理由は？",
        "choices": [
          "freeの表示は常に間違っている",
          "ページキャッシュがメモリを使っており、必要になれば解放されるため",
          "スワップが必ず助けてくれるため",
          "メモリは無限に圧縮できるため"
        ],
        "answer": 1,
        "why": "Linuxは空きメモリをファイルキャッシュに使う。実際に見るべきはavailableの値。availableが枯渇して初めて本当のメモリ不足。"
      },
      {
        "q": "シグナル SIGTERM と SIGKILL の違いは？",
        "choices": [
          "違いはない",
          "SIGTERMはプロセスが後片付け（ハンドラ処理）できるが、SIGKILLは即時強制終了で処理できない",
          "SIGKILLの方が穏やか",
          "SIGTERMは再起動、SIGKILLは停止"
        ],
        "answer": 1,
        "why": "だから終了はまずSIGTERM、タイムアウト後にSIGKILLが基本手順。KubernetesのterminationGracePeriodもこの考え方。"
      }
    ]
  },
  {
    "day": 2,
    "date": "2026-12-10",
    "theme": "ネットワーク基礎：DNSとTCP",
    "intro": "「サービスに繋がらない」の多くはアプリではなく名前解決か接続の問題。DNSがどう引かれ、TCP接続がどう始まるかを知ると、curlのエラー文から原因の層を特定できるようになる。",
    "diagram": "<svg viewBox=\"0 0 680 330\" xmlns=\"http://www.w3.org/2000/svg\" role=\"img\" aria-label=\"DNS名前解決とTCPハンドシェイク\" font-family=\"-apple-system,Hiragino Sans,Noto Sans JP,sans-serif\"><defs><marker id=\"ah\" markerWidth=\"8\" markerHeight=\"8\" refX=\"7\" refY=\"3\" orient=\"auto\"><path d=\"M0,0 L7,3 L0,6 Z\" fill=\"#a1a1aa\"/></marker></defs>\n<text x=\"340\" y=\"24\" fill=\"#f2f2f3\" font-size=\"13\" font-weight=\"700\" text-anchor=\"middle\">DNS 名前解決の流れ（example.com）</text>\n<rect x=\"5\" y=\"44\" width=\"100\" height=\"42\" fill=\"#1d1d21\" stroke=\"#2a2a2e\" rx=\"8\"/><text x=\"55\" y=\"62\" fill=\"#f2f2f3\" font-size=\"13\" font-weight=\"700\" text-anchor=\"middle\">ブラウザ</text><text x=\"55\" y=\"78\" fill=\"#a1a1aa\" font-size=\"11\" text-anchor=\"middle\">キャッシュ確認</text>\n<rect x=\"135\" y=\"44\" width=\"100\" height=\"42\" fill=\"#1d1d21\" stroke=\"#2a2a2e\" rx=\"8\"/><text x=\"185\" y=\"62\" fill=\"#f2f2f3\" font-size=\"13\" font-weight=\"700\" text-anchor=\"middle\">OS / hosts</text><text x=\"185\" y=\"78\" fill=\"#a1a1aa\" font-size=\"11\" text-anchor=\"middle\">キャッシュ確認</text>\n<rect x=\"265\" y=\"44\" width=\"120\" height=\"42\" fill=\"#222226\" stroke=\"#e5484d\"/><text x=\"325\" y=\"62\" fill=\"#f2f2f3\" font-size=\"13\" font-weight=\"700\" text-anchor=\"middle\">再帰リゾルバ</text><text x=\"325\" y=\"78\" fill=\"#a1a1aa\" font-size=\"11\" text-anchor=\"middle\">ここが辿る</text>\n<rect x=\"415\" y=\"44\" width=\"80\" height=\"42\" fill=\"#1d1d21\" stroke=\"#2a2a2e\" rx=\"8\"/><text x=\"455\" y=\"62\" fill=\"#f2f2f3\" font-size=\"13\" font-weight=\"700\" text-anchor=\"middle\">ルート</text><text x=\"455\" y=\"78\" fill=\"#a1a1aa\" font-size=\"11\" text-anchor=\"middle\">.com はあちら</text>\n<rect x=\"525\" y=\"44\" width=\"70\" height=\"42\" fill=\"#1d1d21\" stroke=\"#2a2a2e\" rx=\"8\"/><text x=\"560\" y=\"62\" fill=\"#f2f2f3\" font-size=\"13\" font-weight=\"700\" text-anchor=\"middle\">TLD</text><text x=\"560\" y=\"78\" fill=\"#a1a1aa\" font-size=\"11\" text-anchor=\"middle\">権威はあちら</text>\n<rect x=\"610\" y=\"44\" width=\"65\" height=\"42\" fill=\"#1d1d21\" stroke=\"#2a2a2e\" rx=\"8\"/><text x=\"642\" y=\"62\" fill=\"#f2f2f3\" font-size=\"13\" font-weight=\"700\" text-anchor=\"middle\">権威DNS</text><text x=\"642\" y=\"78\" fill=\"#a1a1aa\" font-size=\"11\" text-anchor=\"middle\">最終回答</text>\n<path d=\"M105,65 L131,65\" stroke=\"#a1a1aa\" stroke-width=\"1.5\" fill=\"none\" marker-end=\"url(#ah)\"/><path d=\"M235,65 L261,65\" stroke=\"#a1a1aa\" stroke-width=\"1.5\" fill=\"none\" marker-end=\"url(#ah)\"/><path d=\"M385,65 L411,65\" stroke=\"#a1a1aa\" stroke-width=\"1.5\" fill=\"none\" marker-end=\"url(#ah)\"/><path d=\"M495,65 L521,65\" stroke=\"#a1a1aa\" stroke-width=\"1.5\" fill=\"none\" marker-end=\"url(#ah)\"/><path d=\"M595,65 L606,65\" stroke=\"#a1a1aa\" stroke-width=\"1.5\" fill=\"none\" marker-end=\"url(#ah)\"/>\n<path d=\"M642,86 C642,118 340,112 330,92\" stroke=\"#46a758\" stroke-width=\"1.5\" fill=\"none\" marker-end=\"url(#ah)\"/>\n<text x=\"490\" y=\"112\" fill=\"#46a758\" font-size=\"11\" text-anchor=\"middle\">IPアドレスを回答 → キャッシュ（TTL の間有効）</text>\n<text x=\"340\" y=\"152\" fill=\"#f2f2f3\" font-size=\"13\" font-weight=\"700\" text-anchor=\"middle\">TCP 3ウェイハンドシェイク（接続確立に最低 1 RTT）</text>\n<text x=\"140\" y=\"182\" fill=\"#f2f2f3\" font-size=\"13\" font-weight=\"700\" text-anchor=\"middle\">クライアント</text><text x=\"540\" y=\"182\" fill=\"#f2f2f3\" font-size=\"13\" font-weight=\"700\" text-anchor=\"middle\">サーバ</text>\n<path d=\"M140,192 L140,300\" stroke=\"#2a2a2e\" stroke-width=\"2\"/><path d=\"M540,192 L540,300\" stroke=\"#2a2a2e\" stroke-width=\"2\"/>\n<path d=\"M144,210 L536,228\" stroke=\"#a1a1aa\" stroke-width=\"1.5\" fill=\"none\" marker-end=\"url(#ah)\"/><text x=\"340\" y=\"208\" fill=\"#e5484d\" font-size=\"12\" font-weight=\"700\" text-anchor=\"middle\">1. SYN（接続したい）</text>\n<path d=\"M536,248 L144,266\" stroke=\"#a1a1aa\" stroke-width=\"1.5\" fill=\"none\" marker-end=\"url(#ah)\"/><text x=\"340\" y=\"246\" fill=\"#e5484d\" font-size=\"12\" font-weight=\"700\" text-anchor=\"middle\">2. SYN+ACK（いいよ、こちらからも）</text>\n<path d=\"M144,282 L536,296\" stroke=\"#a1a1aa\" stroke-width=\"1.5\" fill=\"none\" marker-end=\"url(#ah)\"/><text x=\"340\" y=\"280\" fill=\"#46a758\" font-size=\"12\" font-weight=\"700\" text-anchor=\"middle\">3. ACK（了解、通信開始）</text>\n</svg>",
    "questions": [
      {
        "q": "ブラウザが example.com を開くとき、一般的な名前解決の順序は？",
        "choices": [
          "いきなりルートDNSへ問い合わせる",
          "ブラウザ/OSキャッシュ → hosts → 再帰リゾルバ（権威DNSを辿る）",
          "必ずhostsファイルのみ",
          "TCP接続の後に名前解決する"
        ],
        "answer": 1,
        "why": "キャッシュとhostsが先。障害時は「どの層のキャッシュが古いか」を切り分けるのが定石。"
      },
      {
        "q": "DNSのTTLを短くする（例: 60秒）メリットと代償は？",
        "choices": [
          "メリットなし",
          "切り替えが早く反映されるが、問い合わせが増え権威DNSへの負荷と名前解決の遅延が増える",
          "セキュリティが必ず上がる",
          "レコードが自動で複製される"
        ],
        "answer": 1,
        "why": "フェイルオーバー前はTTLを短く、安定後は戻すのが典型運用。短いままは負荷とレイテンシの損。"
      },
      {
        "q": "TCPの3ウェイハンドシェイクの正しい順序は？",
        "choices": [
          "ACK → SYN → FIN",
          "SYN → SYN+ACK → ACK",
          "SYN → FIN → ACK",
          "PSH → SYN → ACK"
        ],
        "answer": 1,
        "why": "この往復があるため、接続確立には最低1 RTTかかる。TLSを重ねるとさらに往復が増える。"
      },
      {
        "q": "curl で「Connection refused」と返る場合、最も可能性が高いのは？",
        "choices": [
          "DNSが引けていない",
          "宛先ホストには到達したが、そのポートで待ち受けているプロセスがない（またはRSTが返った）",
          "TLS証明書の期限切れ",
          "HTTPステータス500"
        ],
        "answer": 1,
        "why": "refusedはホスト到達後の拒否。タイムアウト（FWでドロップ等）や名前解決失敗とは層が違う。"
      },
      {
        "q": "TIME_WAIT 状態のソケットが大量に溜まる主な原因は？",
        "choices": [
          "受信側が遅い",
          "接続を能動的に閉じた側が、遅延パケットに備えて一定時間ソケットを保持するため。短時間に大量の短命接続を張るクライアントで起きやすい",
          "DNSのTTLが長い",
          "MTUが合っていない"
        ],
        "answer": 1,
        "why": "TIME_WAIT自体は正常な仕組み。問題化する場合は接続プールやkeep-aliveの導入で接続数そのものを減らすのが本質対策。"
      }
    ]
  },
  {
    "day": 3,
    "date": "2026-12-11",
    "theme": "AWS基礎：VPCとサブネット",
    "intro": "VPCはAWS上の自分のネットワーク区画。サブネット、ルートテーブル、セキュリティグループの3点が分かれば、「EC2に繋がらない」「ALBだけ公開したい」といった基本設計と切り分けができる。",
    "diagram": "<svg viewBox=\"0 0 680 370\" xmlns=\"http://www.w3.org/2000/svg\" role=\"img\" aria-label=\"VPCとサブネット構成\" font-family=\"-apple-system,Hiragino Sans,Noto Sans JP,sans-serif\"><defs><marker id=\"ah\" markerWidth=\"8\" markerHeight=\"8\" refX=\"7\" refY=\"3\" orient=\"auto\"><path d=\"M0,0 L7,3 L0,6 Z\" fill=\"#a1a1aa\"/></marker></defs>\n<rect x=\"10\" y=\"34\" width=\"660\" height=\"326\" fill=\"none\" stroke=\"#e5484d\" stroke-width=\"1.5\" rx=\"12\"/>\n<text x=\"26\" y=\"58\" fill=\"#e5484d\" font-size=\"13\" font-weight=\"700\">VPC（10.0.0.0/16 ≒ 65,536 IP）</text>\n<rect x=\"270\" y=\"16\" width=\"140\" height=\"36\" fill=\"#222226\" stroke=\"#e5484d\" rx=\"8\"/><text x=\"340\" y=\"39\" fill=\"#f2f2f3\" font-size=\"13\" font-weight=\"700\" text-anchor=\"middle\">🌐 インターネット</text>\n<rect x=\"285\" y=\"66\" width=\"110\" height=\"34\" fill=\"#1d1d21\" stroke=\"#2a2a2e\" rx=\"8\"/><text x=\"340\" y=\"88\" fill=\"#f2f2f3\" font-size=\"13\" font-weight=\"700\" text-anchor=\"middle\">IGW</text>\n<path d=\"M340,52 L340,62\" stroke=\"#a1a1aa\" stroke-width=\"1.5\" fill=\"none\" marker-end=\"url(#ah)\"/>\n<rect x=\"30\" y=\"76\" width=\"290\" height=\"264\" fill=\"none\" stroke=\"#2a2a2e\" rx=\"10\"/><text x=\"46\" y=\"98\" fill=\"#a1a1aa\" font-size=\"11\" text-anchor=\"start\">AZ-a</text>\n<rect x=\"360\" y=\"76\" width=\"290\" height=\"264\" fill=\"none\" stroke=\"#2a2a2e\" rx=\"10\"/><text x=\"376\" y=\"98\" fill=\"#a1a1aa\" font-size=\"11\" text-anchor=\"start\">AZ-b（AZ障害に備え分散）</text>\n<rect x=\"46\" y=\"110\" width=\"258\" height=\"86\" fill=\"#233026\" stroke=\"#46a758\" rx=\"8\"/><text x=\"175\" y=\"132\" fill=\"#46a758\" font-size=\"13\" font-weight=\"700\" text-anchor=\"middle\">パブリックサブネット</text><text x=\"175\" y=\"152\" fill=\"#a1a1aa\" font-size=\"11\" text-anchor=\"middle\">IGWへのルートあり → ALB / NAT GW</text><text x=\"175\" y=\"170\" fill=\"#a1a1aa\" font-size=\"11\" text-anchor=\"middle\">インターネットから到達可能</text>\n<rect x=\"46\" y=\"212\" width=\"258\" height=\"110\" fill=\"#1d1d21\" stroke=\"#2a2a2e\" rx=\"8\"/><text x=\"175\" y=\"234\" fill=\"#f2f2f3\" font-size=\"13\" font-weight=\"700\" text-anchor=\"middle\">プライベートサブネット</text><text x=\"175\" y=\"254\" fill=\"#a1a1aa\" font-size=\"11\" text-anchor=\"middle\">IGWへのルートなし → EC2 / RDS</text><text x=\"175\" y=\"272\" fill=\"#a1a1aa\" font-size=\"11\" text-anchor=\"middle\">外向きが必要なら NAT GW 経由</text><text x=\"175\" y=\"290\" fill=\"#a1a1aa\" font-size=\"11\" text-anchor=\"middle\">SGはステートフル（戻り通信は自動許可）</text>\n<rect x=\"376\" y=\"110\" width=\"258\" height=\"86\" fill=\"#233026\" stroke=\"#46a758\" rx=\"8\"/><text x=\"505\" y=\"132\" fill=\"#46a758\" font-size=\"13\" font-weight=\"700\" text-anchor=\"middle\">パブリックサブネット</text><text x=\"505\" y=\"152\" fill=\"#a1a1aa\" font-size=\"11\" text-anchor=\"middle\">IGWへのルートあり → ALB / NAT GW</text><text x=\"505\" y=\"170\" fill=\"#a1a1aa\" font-size=\"11\" text-anchor=\"middle\">インターネットから到達可能</text>\n<rect x=\"376\" y=\"212\" width=\"258\" height=\"110\" fill=\"#1d1d21\" stroke=\"#2a2a2e\" rx=\"8\"/><text x=\"505\" y=\"234\" fill=\"#f2f2f3\" font-size=\"13\" font-weight=\"700\" text-anchor=\"middle\">プライベートサブネット</text><text x=\"505\" y=\"254\" fill=\"#a1a1aa\" font-size=\"11\" text-anchor=\"middle\">IGWへのルートなし → EC2 / RDS</text><text x=\"505\" y=\"272\" fill=\"#a1a1aa\" font-size=\"11\" text-anchor=\"middle\">外向きが必要なら NAT GW 経由</text><text x=\"505\" y=\"290\" fill=\"#a1a1aa\" font-size=\"11\" text-anchor=\"middle\">ALB は L7（パス/ホスト）で振り分け</text>\n<path d=\"M300,100 C260,120 220,130 190,142\" stroke=\"#a1a1aa\" stroke-width=\"1.5\" fill=\"none\" marker-end=\"url(#ah)\"/>\n<path d=\"M380,100 C420,120 460,130 490,142\" stroke=\"#a1a1aa\" stroke-width=\"1.5\" fill=\"none\" marker-end=\"url(#ah)\"/>\n<path d=\"M175,196 L175,208\" stroke=\"#a1a1aa\" stroke-width=\"1.5\" fill=\"none\" marker-end=\"url(#ah)\"/><path d=\"M505,196 L505,208\" stroke=\"#a1a1aa\" stroke-width=\"1.5\" fill=\"none\" marker-end=\"url(#ah)\"/>\n</svg>",
    "questions": [
      {
        "q": "パブリックサブネットとプライベートサブネットの違いは？",
        "choices": [
          "置けるサービスの種類",
          "インターネットゲートウェイへのルートがあるかどうか",
          "CIDRの大きさ",
          "AZをまたげるかどうか"
        ],
        "answer": 1,
        "why": "IGWへのルートがあるのがパブリック。プライベートから外向き通信が必要ならNATゲートウェイ経由にする。"
      },
      {
        "q": "セキュリティグループの特徴として正しいのは？",
        "choices": [
          "拒否ルールを書ける",
          "ステートフルで、許可した通信の戻りは自動で許可される。許可ルールのみ",
          "サブネット単位で適用する",
          "番号の小さいルールから評価される"
        ],
        "answer": 1,
        "why": "戻り通信を自動許可するのがSG。対してNACLはステートレスでサブネット単位、拒否も書ける。"
      },
      {
        "q": "VPCのCIDRを /16 で作ると使えるIPアドレス数はおよそ？",
        "choices": [
          "256個",
          "4,096個",
          "65,536個",
          "1,000,000個"
        ],
        "answer": 2,
        "why": "2^(32-16)=65,536。実際はAWSが各サブネットで5個予約する分が差し引かれる。後から広げにくいので初期設計が大事。"
      },
      {
        "q": "マルチAZ構成にする主な目的は？",
        "choices": [
          "レイテンシをゼロにする",
          "1つのAZ（データセンター群）の障害でもサービスを継続できるようにするため",
          "コストを必ず下げられる",
          "デプロイを速くする"
        ],
        "answer": 1,
        "why": "AZは物理的に独立した設備群。単一AZ障害への耐性がマルチAZの本質で、コストとのトレードオフで設計する。"
      },
      {
        "q": "ALB（Application Load Balancer）が振り分け先を決める材料は？",
        "choices": [
          "送信元IPのみ",
          "パスやホスト名などHTTPリクエストの内容（L7）",
          "MACアドレス",
          "インスタンスの起動順"
        ],
        "answer": 1,
        "why": "L7で見られるのがALB。TCP/UDPをそのまま捌くならNLB、という使い分けが基本。"
      }
    ]
  },
  {
    "day": 4,
    "date": "2026-12-12",
    "theme": "可観測性入門：ログ・メトリクス・トレース",
    "intro": "可観測性は「システムの外から観測できる情報で、内部の状態を推測できる度合い」。ログ（出来事の記録）、メトリクス（数値の時系列）、トレース（リクエストの経路）の3本柱を、用途で使い分けるのが基本。",
    "diagram": "<svg viewBox=\"0 0 680 320\" xmlns=\"http://www.w3.org/2000/svg\" role=\"img\" aria-label=\"可観測性の3本柱とFour Golden Signals\" font-family=\"-apple-system,Hiragino Sans,Noto Sans JP,sans-serif\"><defs><marker id=\"ah\" markerWidth=\"8\" markerHeight=\"8\" refX=\"7\" refY=\"3\" orient=\"auto\"><path d=\"M0,0 L7,3 L0,6 Z\" fill=\"#a1a1aa\"/></marker></defs>\n<text x=\"340\" y=\"24\" fill=\"#f2f2f3\" font-size=\"13\" font-weight=\"700\" text-anchor=\"middle\">可観測性の 3 本柱（用途で使い分ける）</text>\n<rect x=\"15\" y=\"44\" width=\"205\" height=\"96\" fill=\"#1d1d21\" stroke=\"#2a2a2e\" rx=\"8\"/><text x=\"117\" y=\"68\" fill=\"#e5484d\" font-size=\"14\" font-weight=\"700\" text-anchor=\"middle\">メトリクス</text><text x=\"117\" y=\"90\" fill=\"#a1a1aa\" font-size=\"11\" text-anchor=\"middle\">数値の時系列・集計</text><text x=\"117\" y=\"108\" fill=\"#a1a1aa\" font-size=\"11\" text-anchor=\"middle\">アラートと傾向把握に</text><text x=\"117\" y=\"126\" fill=\"#a1a1aa\" font-size=\"11\" text-anchor=\"middle\">安価に長期保持できる</text>\n<rect x=\"237\" y=\"44\" width=\"205\" height=\"96\" fill=\"#1d1d21\" stroke=\"#2a2a2e\" rx=\"8\"/><text x=\"340\" y=\"68\" fill=\"#e5484d\" font-size=\"14\" font-weight=\"700\" text-anchor=\"middle\">ログ</text><text x=\"340\" y=\"90\" fill=\"#a1a1aa\" font-size=\"11\" text-anchor=\"middle\">出来事の記録（JSON化）</text><text x=\"340\" y=\"108\" fill=\"#a1a1aa\" font-size=\"11\" text-anchor=\"middle\">原因調査に</text><text x=\"340\" y=\"126\" fill=\"#a1a1aa\" font-size=\"11\" text-anchor=\"middle\">高カーディナリティな値はこちら</text>\n<rect x=\"460\" y=\"44\" width=\"205\" height=\"96\" fill=\"#1d1d21\" stroke=\"#2a2a2e\" rx=\"8\"/><text x=\"562\" y=\"68\" fill=\"#e5484d\" font-size=\"14\" font-weight=\"700\" text-anchor=\"middle\">トレース</text><text x=\"562\" y=\"90\" fill=\"#a1a1aa\" font-size=\"11\" text-anchor=\"middle\">リクエストの経路</text><text x=\"562\" y=\"108\" fill=\"#a1a1aa\" font-size=\"11\" text-anchor=\"middle\">trace_id を伝播して辿る</text><text x=\"562\" y=\"126\" fill=\"#a1a1aa\" font-size=\"11\" text-anchor=\"middle\">「どの区間が遅いか」に</text>\n<text x=\"340\" y=\"176\" fill=\"#f2f2f3\" font-size=\"13\" font-weight=\"700\" text-anchor=\"middle\">Four Golden Signals（まずこの4つを監視）</text>\n<rect x=\"15\" y=\"192\" width=\"155\" height=\"66\" fill=\"#222226\" stroke=\"#2a2a2e\" rx=\"8\"/><text x=\"92\" y=\"220\" fill=\"#f2f2f3\" font-size=\"13\" font-weight=\"700\" text-anchor=\"middle\">レイテンシ</text><text x=\"92\" y=\"240\" fill=\"#a1a1aa\" font-size=\"11\" text-anchor=\"middle\">応答にかかる時間</text>\n<rect x=\"182\" y=\"192\" width=\"155\" height=\"66\" fill=\"#222226\" stroke=\"#2a2a2e\" rx=\"8\"/><text x=\"260\" y=\"220\" fill=\"#f2f2f3\" font-size=\"13\" font-weight=\"700\" text-anchor=\"middle\">トラフィック</text><text x=\"260\" y=\"240\" fill=\"#a1a1aa\" font-size=\"11\" text-anchor=\"middle\">需要の量（req/s 等）</text>\n<rect x=\"349\" y=\"192\" width=\"155\" height=\"66\" fill=\"#222226\" stroke=\"#2a2a2e\" rx=\"8\"/><text x=\"427\" y=\"220\" fill=\"#f2f2f3\" font-size=\"13\" font-weight=\"700\" text-anchor=\"middle\">エラー</text><text x=\"427\" y=\"240\" fill=\"#a1a1aa\" font-size=\"11\" text-anchor=\"middle\">失敗率（5xx 等）</text>\n<rect x=\"516\" y=\"192\" width=\"155\" height=\"66\" fill=\"#222226\" stroke=\"#e5484d\" rx=\"8\"/><text x=\"594\" y=\"220\" fill=\"#f2f2f3\" font-size=\"13\" font-weight=\"700\" text-anchor=\"middle\">飽和度</text><text x=\"594\" y=\"240\" fill=\"#a1a1aa\" font-size=\"11\" text-anchor=\"middle\">リソースの逼迫具合</text>\n<text x=\"340\" y=\"290\" fill=\"#a1a1aa\" font-size=\"11\" text-anchor=\"middle\">コストは Golden Signals には含まれない</text>\n</svg>",
    "questions": [
      {
        "q": "アラートに向いているのは主にどれ？",
        "choices": [
          "全リクエストの詳細ログ",
          "メトリクス（集計された数値の時系列）",
          "ソースコード",
          "設定ファイルの差分"
        ],
        "answer": 1,
        "why": "アラートは「率や量の異常」を継続監視する仕事。メトリクスは安価に長期保持でき閾値判定に向く。ログは原因調査用。"
      },
      {
        "q": "メトリクスのカーディナリティ爆発が起きる典型例は？",
        "choices": [
          "CPU使用率を1分間隔で取る",
          "ラベルにユーザーIDやリクエストIDなど値の種類が無数にあるものを含める",
          "ホスト名をラベルに入れる",
          "メトリクス名を英語にする"
        ],
        "answer": 1,
        "why": "ラベルの組み合わせごとに時系列が増える。高カーディナリティな値はログやトレースに持たせるのが定石。"
      },
      {
        "q": "構造化ログ（JSONログ）の利点は？",
        "choices": [
          "人間が読みやすくなることだけ",
          "フィールド単位で検索・集計でき、機械処理に向く",
          "容量が必ず減る",
          "自動で暗号化される"
        ],
        "answer": 1,
        "why": "level、request_id、user_idなどをフィールド化しておくと、障害時に「このリクエストの全ログ」を一瞬で引ける。"
      },
      {
        "q": "分散トレーシングでリクエストを跨いで辿れるのは何のおかげ？",
        "choices": [
          "全サービスで同じ言語を使う",
          "trace_id をサービス間の呼び出しで伝播させる",
          "時刻を全サーバで同期するだけ",
          "ログを1か所に集める"
        ],
        "answer": 1,
        "why": "trace_idとspanの親子関係で1リクエストの経路図が描ける。「どの区間が遅いか」の特定に使う。"
      },
      {
        "q": "「Four Golden Signals」に含まれないのは？",
        "choices": [
          "レイテンシ",
          "トラフィック",
          "エラー",
          "コスト"
        ],
        "answer": 3,
        "why": "レイテンシ、トラフィック、エラー、サチュレーション（飽和度）の4つ。まずこの4つを押さえるのがSREの基本。"
      }
    ]
  },
  {
    "day": 5,
    "date": "2026-12-13",
    "theme": "コンテナ基礎：Dockerの仕組み",
    "intro": "コンテナは「プロセスに隔離された見え方と資源制限を与えたもの」。VMとの違い、イメージのレイヤ構造、リソース制限の考え方を押さえると、本番のコンテナ障害の見え方が変わる。",
    "diagram": "<svg viewBox=\"0 0 680 320\" xmlns=\"http://www.w3.org/2000/svg\" role=\"img\" aria-label=\"Dockerイメージのレイヤー構造\" font-family=\"-apple-system,Hiragino Sans,Noto Sans JP,sans-serif\"><defs><marker id=\"ah\" markerWidth=\"8\" markerHeight=\"8\" refX=\"7\" refY=\"3\" orient=\"auto\"><path d=\"M0,0 L7,3 L0,6 Z\" fill=\"#a1a1aa\"/></marker></defs>\n<text x=\"175\" y=\"24\" fill=\"#f2f2f3\" font-size=\"13\" font-weight=\"700\" text-anchor=\"middle\">イメージ = 積み重なったレイヤー</text>\n<rect x=\"45\" y=\"44\" width=\"260\" height=\"40\" fill=\"#222226\" stroke=\"#e5484d\" rx=\"6\"/><text x=\"175\" y=\"61\" fill=\"#f2f2f3\" font-size=\"13\" font-weight=\"700\" text-anchor=\"middle\">アプリのコード（よく変わる）</text><text x=\"175\" y=\"77\" fill=\"#a1a1aa\" font-size=\"11\" text-anchor=\"middle\">Dockerfile では後ろに書く</text>\n<rect x=\"45\" y=\"88\" width=\"260\" height=\"40\" fill=\"#1d1d21\" stroke=\"#2a2a2e\" rx=\"8\"/><text x=\"175\" y=\"105\" fill=\"#f2f2f3\" font-size=\"13\" font-weight=\"700\" text-anchor=\"middle\">依存ライブラリ</text><text x=\"175\" y=\"121\" fill=\"#a1a1aa\" font-size=\"11\" text-anchor=\"middle\">変わりにくい層はキャッシュが効く</text>\n<rect x=\"45\" y=\"132\" width=\"260\" height=\"40\" fill=\"#1d1d21\" stroke=\"#2a2a2e\" rx=\"8\"/><text x=\"175\" y=\"149\" fill=\"#f2f2f3\" font-size=\"13\" font-weight=\"700\" text-anchor=\"middle\">ランタイム（言語処理系）</text><text x=\"175\" y=\"165\" fill=\"#a1a1aa\" font-size=\"11\" text-anchor=\"middle\">他イメージとも共有できる</text>\n<rect x=\"45\" y=\"176\" width=\"260\" height=\"40\" fill=\"#1d1d21\" stroke=\"#2a2a2e\" rx=\"8\"/><text x=\"175\" y=\"193\" fill=\"#f2f2f3\" font-size=\"13\" font-weight=\"700\" text-anchor=\"middle\">ベース OS</text><text x=\"175\" y=\"209\" fill=\"#a1a1aa\" font-size=\"11\" text-anchor=\"middle\">一番下の層</text>\n<path d=\"M305,130 L345,130\" stroke=\"#a1a1aa\" stroke-width=\"1.5\" fill=\"none\" marker-end=\"url(#ah)\"/>\n<rect x=\"355\" y=\"84\" width=\"130\" height=\"92\" fill=\"#233026\" stroke=\"#46a758\" rx=\"8\"/><text x=\"420\" y=\"118\" fill=\"#46a758\" font-size=\"13\" font-weight=\"700\" text-anchor=\"middle\">コンテナ</text><text x=\"420\" y=\"138\" fill=\"#a1a1aa\" font-size=\"11\" text-anchor=\"middle\">レイヤーの上に</text><text x=\"420\" y=\"154\" fill=\"#a1a1aa\" font-size=\"11\" text-anchor=\"middle\">書き込み層を1枚追加</text>\n<text x=\"560\" y=\"24\" fill=\"#f2f2f3\" font-size=\"13\" font-weight=\"700\" text-anchor=\"middle\">VM との違い</text>\n<rect x=\"505\" y=\"44\" width=\"160\" height=\"120\" fill=\"#1d1d21\" stroke=\"#2a2a2e\" rx=\"8\"/><text x=\"585\" y=\"66\" fill=\"#f2f2f3\" font-size=\"13\" font-weight=\"700\" text-anchor=\"middle\">コンテナ</text><text x=\"585\" y=\"86\" fill=\"#a1a1aa\" font-size=\"11\" text-anchor=\"middle\">ホストのカーネルを共有</text><text x=\"585\" y=\"104\" fill=\"#a1a1aa\" font-size=\"11\" text-anchor=\"middle\">軽量・高速に起動</text><text x=\"585\" y=\"122\" fill=\"#a1a1aa\" font-size=\"11\" text-anchor=\"middle\">隔離は VM より弱い</text><text x=\"585\" y=\"146\" fill=\"#a1a1aa\" font-size=\"11\" text-anchor=\"middle\">状態は持たせず使い捨て</text>\n<rect x=\"505\" y=\"176\" width=\"160\" height=\"120\" fill=\"#1d1d21\" stroke=\"#2a2a2e\" rx=\"8\"/><text x=\"585\" y=\"198\" fill=\"#f2f2f3\" font-size=\"13\" font-weight=\"700\" text-anchor=\"middle\">VM</text><text x=\"585\" y=\"218\" fill=\"#a1a1aa\" font-size=\"11\" text-anchor=\"middle\">ゲスト OS を丸ごと実行</text><text x=\"585\" y=\"236\" fill=\"#a1a1aa\" font-size=\"11\" text-anchor=\"middle\">カーネルも個別に持つ</text><text x=\"585\" y=\"254\" fill=\"#a1a1aa\" font-size=\"11\" text-anchor=\"middle\">重いが隔離は強い</text><text x=\"585\" y=\"278\" fill=\"#a1a1aa\" font-size=\"11\" text-anchor=\"middle\">用途で使い分ける</text>\n<text x=\"175\" y=\"252\" fill=\"#a1a1aa\" font-size=\"11\" text-anchor=\"middle\">イメージはイミュータブル（不変）に保つ:</text>\n<text x=\"175\" y=\"272\" fill=\"#a1a1aa\" font-size=\"11\" text-anchor=\"middle\">修正はイメージを作り直して入れ替える</text>\n<text x=\"420\" y=\"252\" fill=\"#a1a1aa\" font-size=\"11\" text-anchor=\"middle\">永続データはボリューム / 外部へ</text>\n<text x=\"420\" y=\"272\" fill=\"#a1a1aa\" font-size=\"11\" text-anchor=\"middle\">ログは標準出力へ流す</text>\n</svg>",
    "questions": [
      {
        "q": "コンテナとVMの本質的な違いは？",
        "choices": [
          "コンテナの方が常に速い",
          "コンテナはホストのカーネルを共有し、VMはゲストOS（カーネル含む）を丸ごと動かす",
          "VMにはネットワークがない",
          "コンテナは再起動できない"
        ],
        "answer": 1,
        "why": "カーネル共有ゆえに軽量・高速だが、隔離の強さはVMに劣る。用途で使い分ける。"
      },
      {
        "q": "Dockerイメージのレイヤ構造の利点は？",
        "choices": [
          "イメージが必ず小さくなる",
          "変更のない層をキャッシュ・共有でき、ビルドと配布が速くなる",
          "セキュリティが自動で担保される",
          "レイヤ数に制限がない"
        ],
        "answer": 1,
        "why": "だからDockerfileは「変わりにくい命令を先、変わりやすいものを後」に書くのが定石。"
      },
      {
        "q": "コンテナにメモリ制限（limit）を付けない場合のリスクは？",
        "choices": [
          "起動が遅くなる",
          "1コンテナのメモリ暴走がホスト全体を巻き込み、他コンテナやホストのOOMを引き起こす",
          "ネットワークが使えない",
          "ログが出力されない"
        ],
        "answer": 1,
        "why": "制限は自衛であり相互保護。本番では必ずrequests/limits相当の設計をする（K8sも同じ考え方）。"
      },
      {
        "q": "コンテナのログや一時ファイルの扱いで推奨されるのは？",
        "choices": [
          "コンテナ内に溜め続ける",
          "標準出力に流し、永続化したいデータはボリュームや外部ストレージに置く",
          "再起動のたびに手で退避する",
          "イメージに焼き込む"
        ],
        "answer": 1,
        "why": "コンテナは使い捨て前提。状態を持たせない設計（ステートレス化）が運用を劇的に楽にする。"
      },
      {
        "q": "「イメージはイミュータブル（不変）」に保つ理由は？",
        "choices": [
          "容量削減のためだけ",
          "同じイメージ＝同じ中身が保証され、「あのサーバだけ違う」系の不整合を防げるため",
          "ビルドが不要になるため",
          "ライセンス上の義務"
        ],
        "answer": 1,
        "why": "稼働中コンテナへSSHして直す運用は不変性を壊す。修正はイメージを作り直して入れ替えるのが原則。"
      }
    ]
  },
  {
    "day": 6,
    "date": "2026-12-14",
    "theme": "SLO入門：SLI / SLO / エラーバジェット",
    "intro": "SLOは「サービスの良さ」の数値目標。測り方（SLI）、目標（SLO）、許容できる失敗の残量（エラーバジェット）の3点セットで、信頼性への投資と開発速度のバランスを感覚ではなく数字で決める仕組み。",
    "diagram": "<svg viewBox=\"0 0 680 300\" xmlns=\"http://www.w3.org/2000/svg\" role=\"img\" aria-label=\"エラーバジェットの消費\" font-family=\"-apple-system,Hiragino Sans,Noto Sans JP,sans-serif\"><defs><marker id=\"ah\" markerWidth=\"8\" markerHeight=\"8\" refX=\"7\" refY=\"3\" orient=\"auto\"><path d=\"M0,0 L7,3 L0,6 Z\" fill=\"#a1a1aa\"/></marker></defs>\n<text x=\"340\" y=\"24\" fill=\"#f2f2f3\" font-size=\"13\" font-weight=\"700\" text-anchor=\"middle\">エラーバジェット: SLO 99.9% = 30日で約43分まで失敗してよい</text>\n<path d=\"M70,50 L70,230 L470,230\" stroke=\"#a1a1aa\" stroke-width=\"1.5\" fill=\"none\"/>\n<text x=\"60\" y=\"60\" fill=\"#a1a1aa\" font-size=\"11\" text-anchor=\"end\">残量100%</text>\n<text x=\"60\" y=\"235\" fill=\"#a1a1aa\" font-size=\"11\" text-anchor=\"end\">0%</text>\n<text x=\"270\" y=\"256\" fill=\"#a1a1aa\" font-size=\"11\" text-anchor=\"middle\">時間の経過（30日）→</text>\n<path d=\"M70,60 C180,80 260,120 330,160 C380,190 430,215 470,224\" stroke=\"#e5484d\" stroke-width=\"2.5\" fill=\"none\"/>\n<text x=\"300\" y=\"105\" fill=\"#e5484d\" font-size=\"12\" font-weight=\"700\">バジェット消費ペース</text>\n<path d=\"M70,60 L470,230\" stroke=\"#46a758\" stroke-width=\"1.5\" stroke-dasharray=\"5 4\" fill=\"none\"/>\n<text x=\"330\" y=\"215\" fill=\"#46a758\" font-size=\"11\">想定ペース（均等消費）</text>\n<rect x=\"490\" y=\"50\" width=\"175\" height=\"180\" fill=\"#1d1d21\" stroke=\"#2a2a2e\" rx=\"8\"/>\n<text x=\"577\" y=\"76\" fill=\"#f2f2f3\" font-size=\"13\" font-weight=\"700\" text-anchor=\"middle\">枯渇したら？</text>\n<text x=\"577\" y=\"102\" fill=\"#a1a1aa\" font-size=\"11\" text-anchor=\"middle\">新機能リリースを凍結し</text>\n<text x=\"577\" y=\"120\" fill=\"#a1a1aa\" font-size=\"11\" text-anchor=\"middle\">信頼性改善に集中する</text>\n<text x=\"577\" y=\"146\" fill=\"#e5484d\" font-size=\"11\" font-weight=\"700\" text-anchor=\"middle\">99.9% → 43分 / 30日</text>\n<text x=\"577\" y=\"166\" fill=\"#a1a1aa\" font-size=\"11\" text-anchor=\"middle\">99.99% → 4.3分 / 30日</text>\n<text x=\"577\" y=\"192\" fill=\"#a1a1aa\" font-size=\"11\" text-anchor=\"middle\">SLA = 顧客との契約（補償あり）</text>\n<text x=\"577\" y=\"210\" fill=\"#a1a1aa\" font-size=\"11\" text-anchor=\"middle\">SLO = 内部目標（SLAより厳しめ）</text>\n<text x=\"340\" y=\"284\" fill=\"#a1a1aa\" font-size=\"11\" text-anchor=\"middle\">100% を目指さない: コストが跳ね上がり、ユーザーは差を知覚できない</text>\n</svg>",
    "questions": [
      {
        "q": "良いSLIの例として最も適切なのは？",
        "choices": [
          "サーバのCPU使用率",
          "リクエストのうち成功（または期限内に応答）した割合",
          "デプロイ回数",
          "コードの行数"
        ],
        "answer": 1,
        "why": "SLIはユーザー体験に近い指標で測る。CPUは手段の指標であって、体験そのものではない。"
      },
      {
        "q": "可用性SLO 99.9% の場合、30日間で許容できるダウンタイムはおよそ？",
        "choices": [
          "4.3分",
          "43分",
          "7.2時間",
          "3日"
        ],
        "answer": 1,
        "why": "30日×0.1% ≒ 43分。99.9%と99.99%（4.3分）の差は運用の難易度が桁違いになる。"
      },
      {
        "q": "エラーバジェットが枯渇したときの典型的な運用は？",
        "choices": [
          "SLOをこっそり下げる",
          "新機能のリリースを凍結し、信頼性改善に集中する",
          "アラートを止める",
          "測定をやめる"
        ],
        "answer": 1,
        "why": "バジェットは「攻めていい残量」の共有言語。枯渇＝信頼性への投資フェーズ、という合意を事前に作るのが肝。"
      },
      {
        "q": "SLOを100%にしない理由は？",
        "choices": [
          "測定できないから",
          "100%はコストが無限大に近づき、ユーザーもその差を知覚できないため。余剰の信頼性より開発速度に回す方が価値がある",
          "法律で禁止されている",
          "100%は技術的に定義できない"
        ],
        "answer": 1,
        "why": "信頼性は高ければ良いものではなく、コストとの最適点がある。SLOはその最適点を明示する道具。"
      },
      {
        "q": "SLAとSLOの違いは？",
        "choices": [
          "同じもの",
          "SLAは顧客との契約（違反時の補償などを含む）、SLOは内部目標",
          "SLOの方が契約として重い",
          "SLAは社内用語"
        ],
        "answer": 1,
        "why": "通常、SLAはSLOより緩く設定する。内部目標を先に割って気づけるようにするため。"
      }
    ]
  },
  {
    "day": 7,
    "date": "2026-12-15",
    "theme": "週次シナリオ：深夜の5xx急増",
    "intro": "シナリオ問題。状況: 深夜2時、WebサービスのALBで5xxエラー率が通常0.1%から8%へ急増しアラートが発火。あなたはオンコール担当。実務の判断順序で答えてください。",
    "diagram": "<svg viewBox=\"0 0 680 350\" xmlns=\"http://www.w3.org/2000/svg\" role=\"img\" aria-label=\"深夜5xx急増の切り分けフロー\" font-family=\"-apple-system,Hiragino Sans,Noto Sans JP,sans-serif\"><defs><marker id=\"ah\" markerWidth=\"8\" markerHeight=\"8\" refX=\"7\" refY=\"3\" orient=\"auto\"><path d=\"M0,0 L7,3 L0,6 Z\" fill=\"#a1a1aa\"/></marker></defs>\n<rect x=\"230\" y=\"10\" width=\"220\" height=\"42\" fill=\"#2a1215\" stroke=\"#e5484d\" rx=\"8\"/><text x=\"340\" y=\"30\" fill=\"#e5484d\" font-size=\"13\" font-weight=\"700\" text-anchor=\"middle\">深夜2時: 5xx が 0.1% → 8%</text><text x=\"340\" y=\"46\" fill=\"#a1a1aa\" font-size=\"11\" text-anchor=\"middle\">アラート発火・オンコール起床</text>\n<path d=\"M340,52 L340,66\" stroke=\"#a1a1aa\" stroke-width=\"1.5\" fill=\"none\" marker-end=\"url(#ah)\"/>\n<rect x=\"200\" y=\"70\" width=\"280\" height=\"46\" fill=\"#1d1d21\" stroke=\"#2a2a2e\" rx=\"8\"/><text x=\"340\" y=\"90\" fill=\"#f2f2f3\" font-size=\"13\" font-weight=\"700\" text-anchor=\"middle\">① 影響範囲と直近の変更を確認</text><text x=\"340\" y=\"107\" fill=\"#a1a1aa\" font-size=\"11\" text-anchor=\"middle\">どのパス / AZ / いつから / デプロイは？</text>\n<path d=\"M340,116 L340,130\" stroke=\"#a1a1aa\" stroke-width=\"1.5\" fill=\"none\" marker-end=\"url(#ah)\"/>\n<rect x=\"215\" y=\"134\" width=\"250\" height=\"42\" fill=\"#222226\" stroke=\"#e5484d\" rx=\"8\"/><text x=\"340\" y=\"153\" fill=\"#f2f2f3\" font-size=\"13\" font-weight=\"700\" text-anchor=\"middle\">② 変更起因か？（大半は Yes）</text><text x=\"340\" y=\"169\" fill=\"#a1a1aa\" font-size=\"11\" text-anchor=\"middle\">新バージョンでのみ発生？</text>\n<path d=\"M340,176 L340,190\" stroke=\"#a1a1aa\" stroke-width=\"1.5\" fill=\"none\" marker-end=\"url(#ah)\"/>\n<rect x=\"200\" y=\"194\" width=\"280\" height=\"46\" fill=\"#233026\" stroke=\"#46a758\" rx=\"8\"/><text x=\"340\" y=\"214\" fill=\"#46a758\" font-size=\"13\" font-weight=\"700\" text-anchor=\"middle\">③ まずロールバックで止血</text><text x=\"340\" y=\"231\" fill=\"#a1a1aa\" font-size=\"11\" text-anchor=\"middle\">原因究明は止血の後</text>\n<path d=\"M340,240 L340,254\" stroke=\"#a1a1aa\" stroke-width=\"1.5\" fill=\"none\" marker-end=\"url(#ah)\"/>\n<rect x=\"60\" y=\"258\" width=\"260\" height=\"46\" fill=\"#1d1d21\" stroke=\"#2a2a2e\" rx=\"8\"/><text x=\"190\" y=\"278\" fill=\"#f2f2f3\" font-size=\"13\" font-weight=\"700\" text-anchor=\"middle\">④ 事実ベースで情報共有</text><text x=\"190\" y=\"295\" fill=\"#a1a1aa\" font-size=\"11\" text-anchor=\"middle\">影響時間・範囲・現在の状態</text>\n<rect x=\"360\" y=\"258\" width=\"260\" height=\"46\" fill=\"#1d1d21\" stroke=\"#2a2a2e\" rx=\"8\"/><text x=\"490\" y=\"278\" fill=\"#f2f2f3\" font-size=\"13\" font-weight=\"700\" text-anchor=\"middle\">⑤ ポストモーテム（blameless）</text><text x=\"490\" y=\"295\" fill=\"#a1a1aa\" font-size=\"11\" text-anchor=\"middle\">仕組みで防ぐ: カナリア+自動ロールバック</text>\n<path d=\"M300,240 C260,252 220,254 200,256\" stroke=\"#a1a1aa\" stroke-width=\"1.5\" fill=\"none\" marker-end=\"url(#ah)\"/>\n<path d=\"M380,240 C420,252 460,254 480,256\" stroke=\"#a1a1aa\" stroke-width=\"1.5\" fill=\"none\" marker-end=\"url(#ah)\"/>\n</svg>",
    "questions": [
      {
        "q": "アラートを受けて最初に確認すべきことは？",
        "choices": [
          "すぐに全サーバを再起動する",
          "影響範囲と継続性（どのパス・どのAZ・いつから・悪化しているか）と、直近の変更（デプロイ/設定変更）の有無",
          "社内チャットに謝罪文を書く",
          "翌朝まで様子を見る"
        ],
        "answer": 1,
        "why": "最初は「何が・どこまで・いつから」。変更起因が最も多いので、変更履歴の確認は最優先級。"
      },
      {
        "q": "10分前にアプリのデプロイがあったと判明。エラーは新バージョンのインスタンスでのみ発生している。次の一手は？",
        "choices": [
          "原因コードを特定するまで調査を続ける",
          "ロールバック（または旧バージョンへの切り戻し）を先に行い、止血してから原因調査",
          "新バージョンの台数を増やす",
          "アラートの閾値を上げる"
        ],
        "answer": 1,
        "why": "障害対応は止血が先、原因究明は後。ユーザー影響の時間を最小化するのが原則。"
      },
      {
        "q": "ロールバックでエラー率は正常に戻った。この後、公式な情報発信として適切なのは？",
        "choices": [
          "何も言わない",
          "影響時間・影響範囲・現在の状態を、事実ベースで関係者/ステータスページに共有する",
          "原因が完全に分かるまで発表しない",
          "「軽微な不具合」とだけ書く"
        ],
        "answer": 1,
        "why": "分かっている事実を早めに共有するのが信頼を守る。原因の断定は調査後でよい。"
      },
      {
        "q": "翌日のポストモーテムで最も重視すべき姿勢は？",
        "choices": [
          "担当者のミスを明確にする",
          "個人の非難ではなく、仕組み（レビュー・検証・段階リリース）のどこで防げたかに焦点を当てる",
          "再発防止策は書かない",
          "関係者以外には非公開にする"
        ],
        "answer": 1,
        "why": "blameless（非難しない）文化が、次回の正直な報告と再発防止の質を決める。"
      },
      {
        "q": "この障害の再発防止として最も効果が高いのは？",
        "choices": [
          "オンコール担当を増やす",
          "カナリアリリース＋自動ロールバック（エラー率監視連動）を導入し、影響を一部ユーザーに限定する",
          "深夜のデプロイを全面禁止する",
          "アラートを敏感にする"
        ],
        "answer": 1,
        "why": "人の注意力に頼らず、仕組みで影響範囲を小さくするのが再発防止の本筋。禁止は速度を落とすだけで質は上がりにくい。"
      }
    ]
  }
];
