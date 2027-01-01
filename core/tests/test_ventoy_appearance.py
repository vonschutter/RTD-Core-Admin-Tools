#:::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::
#::  test_ventoy_appearance.py // Linux
#:: Author(s):    RTD team
#:: Version:      Repository revision
#::
#:: Purpose:      Check the GTK 3 USB creator under light, dark and accessibility themes.
#:: Value:        Catch regressions in Ventoy appearance before deployment.
#:: Usage:        Run from the checkout as a normal user, without sudo.
#:: Examples:     python3 -B -m unittest discover -s core/tests -p test_ventoy_appearance.py
#:: Dependencies: Python 3 unittest and the local RTD checkout; Bash for shell fixtures.
#:::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::

"""Check the GTK 3 USB creator under light, dark and accessibility themes.

Run RTD_NATIVE_GTK_TESTS=1 xvfb-run -a python3 -B -m unittest discover
-s core/tests -p test_ventoy_appearance.py with PyGObject and GTK 3.
Each theme runs in a fresh process with temporary settings, no visible
window, no device discovery and no authorization or disk operations.
"""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


FRONTEND = Path(__file__).resolve().parents[2] / 'modules/oem-ventoy.mod/ventoy-usb-gtk.py'
PROBE = """
import importlib.util
import os
import sys
from unittest.mock import patch

spec = importlib.util.spec_from_file_location('ventoy_gui', sys.argv[1])
gui = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gui)
settings = gui.Gtk.Settings.get_default()
original = (settings.props.gtk_theme_name, settings.props.gtk_application_prefer_dark_theme)
font = settings.props.gtk_font_name
theme = os.environ.get('GTK_THEME')
with patch.object(gui, 'removable_devices', return_value=[]), patch.object(gui.VentoyWindow, 'show_all'):
    win = gui.VentoyWindow()
assert settings.props.gtk_font_name == font
assert os.environ.get('GTK_THEME') == theme
assert win.selected_device() is None and not win.run_button.get_sensitive()
if theme == 'HighContrast':
    assert original == (settings.props.gtk_theme_name, settings.props.gtk_application_prefer_dark_theme)
else:
    assert settings.props.gtk_theme_name == 'Adwaita'
    assert not settings.props.gtk_application_prefer_dark_theme
    view = win.source_view.get_style_context()
    assert view.get_property('background-color', view.get_state()).to_string() == 'rgb(255,255,255)'
    label = win.action_create.get_child().get_style_context()
    assert label.get_color(label.get_state()).to_string() == 'rgb(21,50,80)'
    # The branded heading must not restyle GTK's own title labels.
    provider = gui.Gtk.CssProvider()
    provider.load_from_data(b'.title {color: rgb(91,92,93);}')
    title = gui.Gtk.Label(label='Native title')
    title.get_style_context().add_provider(provider, gui.Gtk.STYLE_PROVIDER_PRIORITY_THEME)
    title.get_style_context().add_class('title')
    assert title.get_style_context().get_color(gui.Gtk.StateFlags.NORMAL).to_string() == 'rgb(91,92,93)'
"""


@unittest.skipUnless(os.environ.get('RTD_NATIVE_GTK_TESTS') == '1' and
                     (os.environ.get('DISPLAY') or os.environ.get('WAYLAND_DISPLAY')),
                     'Requires RTD_NATIVE_GTK_TESTS=1 and a GTK display')
class VentoyAppearanceTests(unittest.TestCase):
    def test_theme_is_process_local_and_high_contrast_is_preserved(self):
        # Check theme is process local and high contrast is preserved.
        with tempfile.TemporaryDirectory() as home:
            config = Path(home) / 'gtk-3.0'
            config.mkdir()
            settings = config / 'settings.ini'
            settings.write_text('[Settings]\ngtk-theme-name=Adwaita\n'
                                'gtk-application-prefer-dark-theme=true\ngtk-font-name=Sans 13\n')
            (config / 'gtk.css').write_text('radiobutton label {color: white;} .view {background: #151515;}')

            for theme in (None, 'Adwaita', 'Adwaita:dark', 'HighContrast'):
                with self.subTest(theme=theme):
                    env = dict(os.environ, HOME=home, XDG_CONFIG_HOME=home, GSETTINGS_BACKEND='memory')
                    env.pop('GTK_THEME', None)
                    if theme:
                        env['GTK_THEME'] = theme
                    result = subprocess.run([sys.executable, '-B', '-c', PROBE, FRONTEND],
                                            env=env, text=True, capture_output=True, timeout=10)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertIn('gtk-application-prefer-dark-theme=true', settings.read_text())
