from django.views.generic import TemplateView


class TransactionListView(TemplateView):

    template_name = "frontend/transaction_list.html"


class TransactionFormView(TemplateView):

    template_name = "frontend/transaction_form.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["transaction_id"] = kwargs.get("pk")
        return context


class ReferencesView(TemplateView):

    template_name = "frontend/references.html"
