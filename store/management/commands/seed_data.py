import random
from django.core.management.base import BaseCommand
from store.models import Product, Review


class Command(BaseCommand):
    help = 'スクレイピング連携・分析検証用の商品およびレビューデータを一括投入します'

    def handle(self, *args, **options):
        self.stdout.write('初期データの投入を開始します...')

        # 1. 親モデル (Product) 8商品の定義 (update_or_createで冪等性を担保)
        # レビュー数内訳: 19*6 + 18*2 = 114 + 36 = 150件
        products_data = [
            {
                'product_code': 'PRD-001',
                'name': '自動広告運用エンジン AdBoost',
                'category': '広告',
                'base_price': 12800,
                'description': 'SNS・検索連動型広告の入札単価をリアルタイム最適化するツールです。',
                'complaint_count': 5,  # 第1位 (不満5件)
                'review_count': 19,
            },
            {
                'product_code': 'PRD-002',
                'name': 'アクセス解析ダッシュボード',
                'category': '分析',
                'base_price': 6500,
                'description': 'Webサイト全体の流入経路と離脱率を直感的に可視化します。',
                'complaint_count': 3,  # 第2位タイ (不満3件・五十音順で先に表示されるべき商品)
                'review_count': 19,
            },
            {
                'product_code': 'PRD-003',
                'name': 'マーケティング分析ツール Pro',
                'category': 'SaaS',
                'base_price': 4200,
                'description': '顧客行動とコンバージョン経路を自動可視化するクラウド分析基盤です。',
                'complaint_count': 3,  # 第2位タイ (不満3件・五十音順でPRD-002の次になるべき商品)
                'review_count': 19,
            },
            {
                'product_code': 'PRD-004',
                'name': 'ステップメール配信自動化クラウド',
                'category': 'MA',
                'base_price': 8900,
                'description': '見込み顧客の行動に合わせてシナリオメールを自動配信します。',
                'complaint_count': 2,  # 第4位 (不満2件)
                'review_count': 19,
            },
            {
                'product_code': 'PRD-005',
                'name': 'SEOキーワード調査スイート',
                'category': '分析',
                'base_price': 3500,
                'description': '競合サイトの流入キーワードと検索順位変動を毎日自動トラッキングします。',
                'complaint_count': 1,  # 第5位 (不満1件)
                'review_count': 19,
            },
            {
                'product_code': 'PRD-006',
                'name': 'SNS口コミモニタリングLite',
                'category': 'SaaS',
                'base_price': 2400,
                'description': 'XやInstagram上のブランド言及をリアルタイム収集します。',
                'complaint_count': 0,  # 第6位 (不満0件)
                'review_count': 19,
            },
            {
                'product_code': 'PRD-007',
                'name': 'ABテスト最適化スタジオ',
                'category': '広告',
                'base_price': 5400,
                'description': 'LPやバナーの出し分け検証とCVR改善を効率化するツールです。',
                'complaint_count': 0,  # 追加商品7
                'review_count': 18,
            },
            {
                'product_code': 'PRD-008',
                'name': '顧客セグメント配信ハブ',
                'category': 'MA',
                'base_price': 7800,
                'description': '購買履歴や行動データをもとに最適な配信セグメントを作成します。',
                'complaint_count': 0,  # 追加商品8
                'review_count': 18,
            },
        ]

        # 既存レビューをクリアして毎回クリーンな件数 (計150件) にする
        Review.objects.all().delete()

        # テスト用コーパス (不満ワード5種: 使いにくい, 遅い, 高い, 悪い, 不満)
        complaint_comments = [
            '管理画面のUIが複雑で非常に使いにくいと感じました。',
            'データの読み込みがとにかく遅いので業務に支障が出ます。',
            '機能に対して月額料金が高いと思います。コスパが見合いません。',
            'サポートの対応が悪い上にマニュアルも分かりづらいです。',
            'アップデート後からエラーが増えており、現状の仕様には不満です。',
        ]

        # 打ち消し表現トラップ (不満ワードを含むが、判定では「0 (不満なし)」にすべき文)
        negation_trap_comments = [
            '最初は慣れが必要ですが、決して使いにくくはないと思います。',
            '導入コストはかかりますが、サポートも充実しており不満はありません。',
            '大量データを処理しても動作が遅いと感じたことはないです。',
            '他社製品と比べても価格が高いとは思いませんでした。',
            'UIの使い勝手が悪いということはなく、毎日快適に使えています。',
        ]

        # 通常のポジティブコメント
        positive_comments = [
            '導入初日からチーム全員が迷わず使えています。素晴らしいツールです。',
            'レポート作成時間が半分以下に短縮されました。大変満足しています。',
            '直感的な操作性でマーケティング施策の改善スピードが上がりました。',
            '必要な機能が過不足なく揃っており、コスパ抜群です。',
            '社内会議の資料作成が劇的に楽になりました。継続利用します。',
            'データの集計精度が高く、意思決定の強力な武器になっています。',
        ]

        review_objects = []
        for item in products_data:
            complaint_num = item.pop('complaint_count')
            target_review_num = item.pop('review_count')
            product, _ = Product.objects.update_or_create(
                product_code=item['product_code'],
                defaults=item,
            )

            # ① 指定件数分の「不満レビュー」を追加 (評価1~2)
            for i in range(complaint_num):
                review_objects.append(Review(
                    product=product,
                    rating=random.choice([1, 2]),
                    comment=complaint_comments[i % len(complaint_comments)],
                ))

            # ② 各商品に必ず2件の「打ち消しトラップレビュー」を追加 (評価4~5)
            for _ in range(2):
                review_objects.append(Review(
                    product=product,
                    rating=random.choice([4, 5]),
                    comment=random.choice(negation_trap_comments),
                ))

            # ③ 残りを「通常ポジティブレビュー」で埋めて合計150件にする (評価4~5)
            remaining = max(0, target_review_num - complaint_num - 2)
            for _ in range(remaining):
                review_objects.append(Review(
                    product=product,
                    rating=random.choice([4, 5]),
                    comment=random.choice(positive_comments),
                ))

        # bulk_create() で1回のSQLクエリにより高速一括保存
        Review.objects.bulk_create(review_objects)
        self.stdout.write(self.style.SUCCESS(
            f'完了: 商品 {Product.objects.count()}件、レビュー {Review.objects.count()}件を一括投入しました!!'
        ))