from django.db.models.signals import post_save
from django.dispatch import receiver
from django.db import transaction


from .models import btb_settlement_models,bill_realisation_models,financial_calculation_models



@receiver(post_save, sender=btb_settlement_models.BTBSettlementPI)
def create_or_update_account_statement(sender, instance, **kwargs):

    with transaction.atomic():

        supplier_name = ""

        btb_lc=""

        if instance.btb_setelment.btb_payment_request and hasattr(instance.btb_setelment.btb_payment_request, "btb_lc"):
            supplier_name = str(instance.btb_setelment.btb_payment_request.btb_lc.supplier)
            btb_lc= str(instance.btb_setelment.btb_payment_request.btb_lc)

        narration_text = f"Payment for - {instance.payment_pi_breakdown.pi_breakdown.pi.parent_file or ''}({instance.payment_pi_breakdown.pi_breakdown.pi.parent_order.order_no}) / {supplier_name} / {btb_lc}/{instance.btb_setelment.id}"

        statement, created = btb_settlement_models.AccountStatement.objects.update_or_create(
            model_name='BTBSettlementPI',
            objects_id=instance.id,
            defaults={
                'account': instance.btb_setelment.account,
                'date': instance.btb_setelment.payment_date,
                'cash_flow': 'cash_out',
                'transaction_type': 'payment',
                'narration': narration_text,
                'amount': instance.payment_value,  # no float()
                'order':instance.payment_pi_breakdown.pi_breakdown.pi.parent_order,
                'file':instance.payment_pi_breakdown.pi_breakdown.pi.parent_file
            }
        )
from django.db.models.signals import post_delete
from django.utils import timezone
@receiver(post_delete, sender=btb_settlement_models.BTBSettlementPI)
def delete_account_statement(sender, instance, **kwargs):
    btb_settlement_models.AccountStatement.objects.filter(
        model_name='BTBSettlementPI',
        objects_id=instance.id
    ).delete()



@receiver(post_save, sender=bill_realisation_models.FundAllocation)
def create_or_update_account_statement(sender, instance, **kwargs):

    with transaction.atomic():

        # Narration তৈরি

        if instance.type == "ecc_pcc":
            file_name = ""
            order_no_name = ""

            # 👉 head tuple → display text
            head = instance.ecc_pcc.get_head_display() if instance.ecc_pcc.head else ""
            purpose = instance.ecc_pcc.purpose or ""
            company = instance.ecc_pcc.finance_company or ""

            if instance.ecc_pcc:
                if getattr(instance.ecc_pcc, "file", None):
                    file_name = str(instance.ecc_pcc.file)

                if getattr(instance.ecc_pcc, "order_no", None):
                    order_no_name = str(instance.ecc_pcc.order_no.order_no)

            # narration build
            narration_text = f"{head} for {purpose}"

            extra = []
            if company:
                extra.append(str(company))
            if file_name:
                extra.append(file_name)
            if order_no_name:
                extra.append(f"({order_no_name})")

            if extra:
                narration_text += " - " + "/".join(extra)


            # update_or_create ব্যবহার
            if instance.amount != 0:
                statement, created = btb_settlement_models.AccountStatement.objects.update_or_create(
                    model_name='FundAllocation',
                    objects_id=instance.id,
                    defaults={
                        'account': instance.account,
                        'date': instance.ecc_pcc.loan_create_date,
                        'cash_flow': 'cash_in',   # তোমার CASHFLOW_CHOICES অনুযায়ী
                        'transaction_type': 'loan_ecc',
                        'narration': narration_text,
                        'amount': instance.amount,
                        'order':instance.ecc_pcc.order_no,
                        'file':instance.ecc_pcc.file
                    }
                )
        else:
            file_name = ""

            if instance.realisation:
                if hasattr(instance.realisation, "file") and instance.realisation.file:
                    file_name = str(instance.realisation.file)

                if hasattr(instance.realisation, "order_no") and instance.realisation.order_no:
                    order_no_name = str(instance.realisation.order_no.order_no)

            narration_text = f"Bill Realized for - {file_name} ({order_no_name})/{instance.realisation.order_no.budget.buyer_name}"

            # update_or_create ব্যবহার
            if instance.amount != 0:
                statement, created = btb_settlement_models.AccountStatement.objects.update_or_create(
                    model_name='FundAllocation',
                    objects_id=instance.id,
                    defaults={
                        'account': instance.account,
                        'date': instance.realisation.realised_date,
                        'cash_flow': 'cash_in',   # তোমার CASHFLOW_CHOICES অনুযায়ী
                        'transaction_type': 'realization',
                        'narration': narration_text,
                        'amount': instance.amount,
                        'order':instance.realisation.order_no,
                        'file':instance.realisation.file
                    }
                )

@receiver(post_delete, sender=bill_realisation_models.FundAllocation)
def delete_account_statement(sender, instance, **kwargs):
    btb_settlement_models.AccountStatement.objects.filter(
        model_name="FundAllocation",
        objects_id=instance.id

    ).delete()




@receiver(post_save, sender=financial_calculation_models.EccPccSettlement)
def create_or_update_ld_settlement_statement(sender, instance, **kwargs):

    with transaction.atomic():

        ld_obj = instance.ld_no

        file_obj = ld_obj.file if ld_obj.file else None
        order_obj = ld_obj.order_no if ld_obj.order_no else None
        finance_company = ld_obj.finance_company

        # Dynamic narration
        parts = [
            "LD Settlement",
            str(finance_company) if finance_company else None,
            str(file_obj) if file_obj else None,
            str(order_obj) if order_obj else None,
            str(ld_obj.ld_no) if ld_obj.ld_no else None,
        ]

        narration_text = " / ".join(filter(None, parts))

        btb_settlement_models.AccountStatement.objects.update_or_create(
            model_name='EccPccSettlement',
            objects_id=instance.id,
            defaults={
                'account': instance.settlement_account,
                'date': instance.deposit_date,
                'cash_flow': 'cash_out',
                'transaction_type': 'LD settlement',
                'narration': narration_text,
                'amount': instance.principle + instance.interset,
                'order': order_obj,
                'file': file_obj
            }
        )


@receiver(post_delete, sender=financial_calculation_models.EccPccSettlement)
def delete_ld_settlement_statement(sender, instance, **kwargs):

    btb_settlement_models.AccountStatement.objects.filter(
        model_name='EccPccSettlement',
        objects_id=instance.id

    ).delete()