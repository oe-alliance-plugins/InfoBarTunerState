from re import search
from setuptools import setup
import setup_translate

pkg = 'Extensions.InfoBarTunerState'
with open('InfoBarTunerState/__init__.py', encoding='utf-8') as f:
    version = search(r'__version__ = "([^"]+)"', f.read()).group(1)  # The version is only kept there.

setup(name='enigma2-plugin-extensions-infobartunerstate',
      version=version,
      description="Show the tuner state as infobar popup",
      package_dir={pkg: 'InfoBarTunerState'},
      packages=[pkg],
      package_data={pkg: ['*.png', 'icons/*.png', 'icons_fullhd/*.png', 'icons_wqhd/*.png', '*.xml', 'locale/*/LC_MESSAGES/*.mo', 'maintainer.info', 'LICENSE']},
      cmdclass=setup_translate.cmdclass,  # for translation
      )
