from django.contrib import admin

from .models import Contrato, Lancamento


class LancamentoInline(admin.TabularInline):
    model = Lancamento
    extra = 0


@admin.register(Contrato)
class ContratoAdmin(admin.ModelAdmin):
    list_display = ("codigo", "arrendante", "cpf", "imovel", "data_inicio", "data_fim")
    search_fields = ("codigo", "arrendante", "cpf")
    inlines = [LancamentoInline]


@admin.register(Lancamento)
class LancamentoAdmin(admin.ModelAdmin):
    list_display = ("contrato", "competencia", "valor")
    list_filter = ("competencia",)
