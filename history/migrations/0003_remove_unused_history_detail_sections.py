from django.db import migrations


REMOVED_KEYS = {
    'recommendation',
    'graphs',
    'reports',
    'uploaded_file_info',
}


def clean_history_details(apps, schema_editor):
    PredictionHistory = apps.get_model('history', 'PredictionHistory')
    for record in PredictionHistory.objects.exclude(details={}):
        details = dict(record.details or {})
        changed = False
        for key in REMOVED_KEYS:
            if key in details:
                details.pop(key)
                changed = True

        if 'file_name' not in details:
            details['file_name'] = (
                record.uploaded_file_info
                or record.data_source
                or 'Not recorded'
            )
            changed = True

        if changed:
            record.details = details
            record.save(update_fields=['details'])


class Migration(migrations.Migration):

    dependencies = [
        ('history', '0002_predictionhistory_details_and_source'),
    ]

    operations = [
        migrations.RunPython(clean_history_details, migrations.RunPython.noop),
    ]
