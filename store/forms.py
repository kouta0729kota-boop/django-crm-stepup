from django import forms
from .models import Review


class ReviewForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        self.product = kwargs.pop('product', None)
        super().__init__(*args, **kwargs)

    class Meta:
        model = Review
        # product と created_at はビュー側・DB側で設定するため除外
        fields = ['rating', 'comment']
        widgets = {
            'rating': forms.Select(
                choices=[
                    (5, '★★★★★ (5)'),
                    (4, '★★★★☆ (4)'),
                    (3, '★★★☆☆ (3)'),
                    (2, '★★☆☆☆ (2)'),
                    (1, '★☆☆☆☆ (1)'),
                ],
                attrs={'class': 'form-select'}
            ),
            'comment': forms.Textarea(
                attrs={
                    'class': 'form-control',
                    'rows': 3,
                    'placeholder': '商品の使い心地や改善点などを入力してください (5文字以上)'
                }
            ),
        }

    def clean_comment(self):
        """コメントのカスタムバリデーション"""
        comment = self.cleaned_data.get('comment', '').strip()
        if len(comment) < 5:
            raise forms.ValidationError('口コミ文章は5文字以上で入力してください。')

        # 1. URL (http:// または https://) の検出
        if 'http://' in comment or 'https://' in comment:
            raise forms.ValidationError('URL を含むレビューは投稿できません。')

        # 2. 同じ商品の直前レビューと完全一致するか確認
        if self.product is not None:
            latest_review = (
                Review.objects.filter(product=self.product)
                .order_by('-created_at', '-id')
                .first()
            )
            if latest_review is not None and latest_review.comment == comment:
                raise forms.ValidationError('同じ内容のレビューが連続して投稿されています。')

        return comment