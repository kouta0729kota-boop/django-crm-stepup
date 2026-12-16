from django.db import models


class Product(models.Model):
    product_code = models.CharField('商品コード', max_length=20, primary_key=True)
    name = models.CharField('商品名', max_length=100)
    category = models.CharField('カテゴリ', max_length=50)
    base_price = models.IntegerField('定価')
    description = models.TextField('商品説明', blank=True)

    def __str__(self):
        return f'{self.product_code}: {self.name}'


class Review(models.Model):
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='reviews',
        verbose_name='対象商品',
    )
    rating = models.IntegerField('評価スコア')
    comment = models.TextField('口コミコメント')
    created_at = models.DateTimeField('投稿日時', auto_now_add=True)

    def __str__(self):
        return f'{self.product.product_code} - ★{self.rating}'