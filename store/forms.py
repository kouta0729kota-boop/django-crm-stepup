from django import forms
from .models import Review


class ReviewForm(forms.ModelForm):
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
        """コメントのカスタムバリデーション（空白のみ・5文字未満を防止）"""
        comment = self.cleaned_data.get('comment', '').strip()
        if len(comment) < 5:
            raise forms.ValidationError('口コミ文章は5文字以上で入力してください。')
        return comment