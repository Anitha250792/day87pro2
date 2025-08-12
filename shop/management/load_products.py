import json
import yaml
from pathlib import Path
from django.conf import settings
from django.core.management.base import BaseCommand
from shop.models import Product

class Command(BaseCommand):
    help = "Load products from JSON or YAML files"

    def handle(self, *args, **kwargs):
        data_dir = Path(settings.BASE_DIR) / 'shop' / 'data'

        # Load JSON
        with open(data_dir / 'products.json') as f:
            products_data = json.load(f)

        # Or load YAML instead:
        # with open(data_dir / 'products.yaml') as f:
        #     products_data = yaml.safe_load(f)

        for prod in products_data:
            Product.objects.update_or_create(
                name=prod['name'],
                defaults={
                    'description': prod.get('description', ''),
                    'price': prod['price'],
                    'stock': prod.get('stock', 0)
                }
            )
        self.stdout.write(self.style.SUCCESS('Products loaded successfully!'))
