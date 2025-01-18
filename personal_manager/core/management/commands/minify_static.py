import os
from csscompressor import compress as css_compress
from jsmin import jsmin

from django.core.management.base import BaseCommand
from django.conf import settings


class Command(BaseCommand):
    help = 'To minify css and js static files'

    def handle(self, *args, **kwargs):
        static_dirs = settings.STATICFILES_DIRS

        for static_dir in static_dirs:
            for root, dirs, files in os.walk(static_dir):
                for file in files:
                    file_path = os.path.join(root, file)

                    # CSS minification
                    if file.endswith('.css') and not file.endswith('.min.css'):
                        self.stdout.write(f'Minification of the CSS file: {file_path}')
                        with open(file_path, 'r') as f:
                            content = f.read()
                        minified_content = css_compress(content)
                        minified_file_path = os.path.join(root, file.replace('.css', '.min.css'))
                        with open(minified_file_path, 'w') as f:
                            f.write(minified_content)

                    # JS minification
                    elif file.endswith('.js') and not file.endswith('.min.js'):
                        self.stdout.write(f'Minification of JS file: {file_path}')
                        with open(file_path, 'r') as f:
                            content = f.read()
                        minified_content = jsmin(content)
                        minified_file_path = os.path.join(root, file.replace('.js', '.min.js'))
                        with open(minified_file_path, 'w') as f:
                            f.write(minified_content)

        self.stdout.write(self.style.SUCCESS('Minification has completed!'))
