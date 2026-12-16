import random
from django.core.management.base import BaseCommand
from store.models import Product, Review


class Command(BaseCommand):
    help = '第9回用：4カテゴリ・8商品・150件の分析コーパスを生成します'

    def handle(self, *args, **options):
        # 既存データのクリア
        Review.objects.all().delete()
        Product.objects.all().delete()

        # 4カテゴリ・8商品のマスターデータ（商品ごとの弱点トピックと平均評価バイアスを設定）
        products_data = [
            ('AU-001', 'ノイズキャンセリングヘッドホン Pro', 'オーディオ', 29800, 'バッテリー', 0.35),
            ('AU-002', '完全ワイヤレスイヤホン Lite', 'オーディオ', 9800, '接続不良', 0.30),
            ('PC-001', 'エルゴノミクス・メカニカルキーボード', 'PC周辺機器', 16500, '操作性・UI', 0.15),
            ('PC-002', '4K対応 USB-C マルチドック', 'PC周辺機器', 12800, '発熱・騒音', 0.40),
            ('HA-001', 'スマート空気清浄機 AirPure', '生活家電', 24800, '発熱・騒音', 0.25),
            ('HA-002', 'コードレススティック掃除機 V8', '生活家電', 34000, '重い・サイズ', 0.35),
            ('MB-001', '大容量モバイルバッテリー 20000mAh', 'モバイル', 6980, '重い・サイズ', 0.20),
            ('MB-002', '超小型 GaN 急速充電器 65W', 'モバイル', 4980, '価格・コスパ', 0.10),
        ]

        products = []
        for code, name, cat, price, weakness, neg_rate in products_data:
            p = Product.objects.create(
                product_code=code,
                name=name,
                category=cat,
                base_price=price,
            )
            products.append((p, weakness, neg_rate))

        # 8種の不満トピック別ネガティブコメントテンプレート
        negative_templates = {
            'バッテリー': [
                'バッテリーの減りが思ったより早く、半日持ちません。',
                '充電の持ちが悪く、外出先で頻繁に充電が必要になります。',
            ],
            '接続不良': [
                'Bluetoothの接続が頻繁に切れてストレスを感じます。',
                'スマホとのペアリングに毎回時間がかかり接続が不安定です。',
            ],
            '発熱・騒音': [
                '長時間使うと本体がかなり熱くなり発熱が気になります。',
                '動作時のファンの騒音が大きく、静かな部屋では目立ちます。',
            ],
            '価格・コスパ': [
                '機能は悪くないですが、価格が高すぎてコスパはいまいちです。',
                'このスペックでこの価格は割高に感じました。',
            ],
            '重い・サイズ': [
                '想像以上に本体が重く、長時間持ち運ぶのは大変です。',
                'サイズが大きすぎてデスクやバッグの中で場所を取ります。',
            ],
            '操作性・UI': [
                '初期設定が分かりにくく、操作性に改善の余地があります。',
                'ボタン配置とUIが直感的ではなく使いづらいです。',
            ],
            '初期不良': [
                '届いた直後から電源が入らず初期不良で交換対応になりました。',
            ],
            '梱包・説明書': [
                '説明書の記載が不足しており、梱包も少し雑な印象でした。',
            ],
        }

        # 打ち消し表現トラップ（高評価だが不満キーワードを含む文脈）
        negation_templates = [
            'バッテリーの持ちについて不満はありません。毎日快適に使えています。',
            '接続が切れることはほとんどありません。音質もクリアで大満足です。',
            '重いというレビューもありましたが、個人的には全く気にならないです。',
            '発熱や騒音は特に感じませんでした。非常に静かで優秀な製品です。',
            '価格以上の価値があり、操作性にも不満はありません。',
        ]

        positive_templates = [
            'デザインが洗練されていて、毎日の作業効率が上がりました。',
            '期待以上のクオリティで、友人にも自信を持っておすすめできます。',
            'コストパフォーマンスに優れており、買って大正解でした。',
            '安定して動作しており、サポート対応も丁寧で安心感があります。',
        ]

        all_topics = list(negative_templates.keys())

        # 合計150件のレビューを生成
        for i in range(150):
            product, weakness, neg_rate = products[i % len(products)]
            rand_val = random.random()

            if rand_val < neg_rate:
                # 低評価（★1〜2）：60%は商品固有の弱点トピック、40%はその他トピック
                topic = weakness if random.random() < 0.6 else random.choice(all_topics)
                comment = random.choice(negative_templates[topic])
                rating = random.choice([1, 2])
            elif rand_val < neg_rate + 0.18:
                # 打ち消しトラップ（★4〜5）
                comment = random.choice(negation_templates)
                rating = random.choice([4, 5])
            else:
                # 通常の高評価（★3〜5）
                comment = random.choice(positive_templates)
                rating = random.choices([3, 4, 5], weights=[15, 45, 40])[0]

            Review.objects.create(
                product=product,
                reviewer_name=f'ユーザー{i+1:03d}',
                rating=rating,
                comment=comment,
            )

        self.stdout.write(self.style.SUCCESS(f'投入完了: 商品 {Product.objects.count()}件 / レビュー {Review.objects.count()}件'))