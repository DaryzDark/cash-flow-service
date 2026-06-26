from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("transactions", views.TransactionViewSet)
router.register("statuses", views.StatusViewSet)
router.register("types", views.OperationTypeViewSet)
router.register("categories", views.CategoryViewSet)
router.register("subcategories", views.SubcategoryViewSet)

urlpatterns = router.urls
