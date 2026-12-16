from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.contrib import messages
from django.db.models import Count, Avg, Q
from django.db.models.functions import Round
from django.utils import timezone
from .models import Product, Review
from .forms import ReviewForm

NEGATION_PHRASES = (
    '不満はありません',
    'ありません',
    'ないです',
    '重くない',
    'なく快適',
    '感じませんでした',
)


def product_list(request):
    """商品一覧画面"""
    products = Product.objects.all().order_by('product_code')
    return render(request, 'store/product_list.html', {
        'products': products,
        'page_title': '取扱商品一覧',
    })


def product_detail(request, product_code):
    """商品詳細画面 + レビュー投稿処理（PRGパターン）"""
    product = get_object_or_404(Product, pk=product_code)

    if request.method == 'POST':
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.product = product
            review.save()
            messages.success(request, 'レビューを投稿しました。ご協力ありがとうございます!')
            return redirect('store:product_detail', product_code=product.product_code)
    else:
        form = ReviewForm()

    reviews = product.reviews.all().order_by('-created_at')
    return render(request, 'store/product_detail.html', {
        'product': product,
        'reviews': reviews,
        'form': form,
    })


@login_required
def marketing_report(request):
    """スクレイピング対象画面 (スタッフ限定・一括出力)"""
    if not request.user.is_staff:
        raise PermissionDenied("スタッフ権限が必要です。")

    now = timezone.now()
    reviews = list(
        Review.objects.select_related('product')
        .all()
        .order_by('product__product_code', '-created_at')
    )

    for review in reviews:
        comment = review.comment or ''
        has_negation = any(phrase in comment for phrase in NEGATION_PHRASES)
        if review.rating is not None and review.rating <= 2 and not has_negation:
            review.claim_flag = '要対応'
        else:
            review.claim_flag = '正常'

        days = (now.date() - timezone.localtime(review.created_at).date()).days
        if days < 0:
            days = 0
        review.elapsed_days_label = f'{days} 日前'

    return render(request, 'store/report.html', {
        'reviews': reviews,
    })


@login_required
def marketing_dashboard(request):
    """Django ORM 集約関数によるBIマーケティング・ダッシュボード（スタッフ限定）"""
    if not request.user.is_staff:
        raise PermissionDenied("スタッフ権限が必要です。")

    kpi = Review.objects.aggregate(
        total_reviews=Count('id'),
        avg_rating=Round(Avg('rating'), 2),
        low_rating_count=Count('id', filter=Q(rating__lte=2)),
        high_rating_count=Count('id', filter=Q(rating__gte=4)),
    )
    total = kpi['total_reviews'] or 1
    kpi['satisfaction_rate'] = round((kpi['high_rating_count'] / total) * 100, 1)

    product_stats = Product.objects.annotate(
        review_count=Count('reviews'),
        avg_score=Round(Avg('reviews__rating'), 2),
        low_count=Count('reviews', filter=Q(reviews__rating__lte=2)),
    ).order_by('-low_count', 'avg_score')

    category_stats = Product.objects.values('category').annotate(
        review_count=Count('reviews'),
        avg_score=Round(Avg('reviews__rating'), 2),
    ).order_by('-review_count')

    negation_q = (
        Q(comment__icontains='不満はありません')
        | Q(comment__icontains='ありません')
        | Q(comment__icontains='ないです')
        | Q(comment__icontains='感じませんでした')
    )
    valid_reviews = Review.objects.exclude(negation_q)

    topics = [
        ('バッテリー', Q(comment__icontains='バッテリー') | Q(comment__icontains='充電')),
        ('接続不良', Q(comment__icontains='接続') | Q(comment__icontains='ペアリング')),
        ('発熱・騒音', Q(comment__icontains='発熱') | Q(comment__icontains='騒音') | Q(comment__icontains='熱く')),
        ('価格・コスパ', Q(comment__icontains='価格') | Q(comment__icontains='コスパ')),
        ('重い・サイズ', Q(comment__icontains='重い') | Q(comment__icontains='サイズ')),
        ('操作性・UI', Q(comment__icontains='操作性') | Q(comment__icontains='初期設定')),
    ]

    topic_labels = []
    topic_counts = []
    for label, query in topics:
        topic_labels.append(label)
        topic_counts.append(valid_reviews.filter(query).count())

    chart_data = {
        'product_labels': [p.product_code for p in product_stats],
        'product_names': [p.name for p in product_stats],
        'product_avg_scores': [float(p.avg_score or 0) for p in product_stats],
        'product_low_counts': [p.low_count for p in product_stats],
        'category_labels': [c['category'] for c in category_stats],
        'category_counts': [c['review_count'] for c in category_stats],
        'topic_labels': topic_labels,
        'topic_counts': topic_counts,
    }

    return render(request, 'store/dashboard.html', {
        'kpi': kpi,
        'product_stats': product_stats,
        'chart_data': chart_data,
        'excluded_negations': Review.objects.filter(negation_q).count(),
    })