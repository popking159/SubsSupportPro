# -*- coding: utf-8 -*-
from __future__ import absolute_import
from __future__ import print_function
from . import _
import os
import re
import shutil
import struct
from twisted.web.client import downloadPage  # type: ignore
import xml.etree.cElementTree
from xml.etree import ElementTree as ET

from Components.Label import Label
from Components.AVSwitch import AVSwitch
from Components.ActionMap import ActionMap
from Components.ConfigList import ConfigList
from Components.Console import Console
from Components.Language import language
from Components.Pixmap import Pixmap
from Components.Sources.List import List
from Components.ConfigList import ConfigListScreen
from Components.config import ConfigText, ConfigSubsection, ConfigDirectory, \
    ConfigYesNo, ConfigPassword, getConfigListEntry, configfile, config
from Screens.MessageBox import MessageBox
from Screens.Screen import Screen
from Screens.VirtualKeyBoard import VirtualKeyBoard
from Tools.Directories import fileExists, SCOPE_SKIN, resolveFilename

from .compat import LanguageEntryComponent, eConnectCallback
from enigma import addFont, ePicLoad, eEnv, getDesktop  # type: ignore
from .utils import toString
from .version import PLUGIN_VERSION as SUBSSUPPORTPRO_VER


import six  # type: ignore

_SUBSPRO_LANGUAGE_FLAG_MAP = {
    "al": "al",
    "sq": "al",
    "sq_al": "al",
    "ar": "ar",
    "bg": "bg",
    "bs": "bs",
    "ca": "ca",
    "cs": "cz",
    "cz": "cz",
    "da": "da",
    "de": "de",
    "el": "gr",
    "en": "en_EN",
    "en_au": "en_AU",
    "en_en": "en_EN",
    "en_gb": "en_UK",
    "en_uk": "en_UK",
    "en_us": "en_US",
    "es": "es",
    "et": "et",
    "fa": "fa",
    "fi": "fi",
    "fr": "fr",
    "fy": "fy",
    "he": "he",
    "hi": "in",
    "hr": "hr",
    "hr_hr": "hr",
    "hu": "hu",
    "id": "id",
    "is": "is",
    "it": "it",
    "ku": "ku",
    "lt": "lt",
    "lv": "lv",
    "nb": "nb_NO",
    "nb_no": "nb_NO",
    "ne": "np",
    "nl": "nl",
    "no": "no_NO",
    "no_no": "no_NO",
    "pl": "pl",
    "pt": "pt_PT",
    "pt_br": "pt_BR",
    "pt_pt": "pt_PT",
    "ro": "ro",
    "ru": "ru",
    "sk": "sk",
    "sl": "sl",
    "rs": "rs",
    "sr": "rs",
    "sr_rs": "rs",
    "sr_yu": "rs",
    "sv": "sv",
    "th": "th",
    "tr": "tr",
    "uk": "ua",
    "ua": "ua",
    "vi": "vn",
    "zh": "zh_CN",
    "zh_cn": "zh_CN",
    "zh_hk": "zh_HK",
}


def _getSubsProLanguageFlag(index, lang_info=None):
    candidates = []
    if index:
        candidates.append(index)
        if "_" in str(index):
            candidates.extend(str(index).split("_", 1))
    if lang_info and len(lang_info) > 2:
        if lang_info and len(lang_info) > 1:
            candidates.append(str(lang_info[1]) + "_" + str(lang_info[2]))
        candidates.append(lang_info[2])
    if lang_info and len(lang_info) > 1:
        candidates.append(lang_info[1])
    for candidate in candidates:
        key = str(candidate).replace("-", "_")
        mapped = _SUBSPRO_LANGUAGE_FLAG_MAP.get(key)
        if mapped:
            return mapped
        mapped = _SUBSPRO_LANGUAGE_FLAG_MAP.get(key.lower())
        if mapped:
            return mapped
    if index:
        return str(index).replace("-", "_")
    return "missing"


_SUBSKINS_PATH = "/usr/lib/enigma2/python/Plugins/Extensions/SubsSupportPro/subskins.xml"
_SUBSKINS_CACHE = None

_THEME_COLOR_ROLES = (
    ("#8e5245", "header"),
    ("#27408b", "border"),
    ("#061425", "background"),
    ("#0a1b2d", "panel"),
    ("#cfe2f3", "scrollbar_border"),
    ("#2c525b", "selection"),
    ("#5d37d9", "accent"),
    ("#45818e", "selection"),
    ("#081a31", "panel"),
    ("#6854a8", "accent"),
)

_SUBSSUPPORTPRO_THEMES = {
    "ember": {"header": "#8e5245", "border": "#27408b", "background": "#061425", "panel": "#0a1b2d", "scrollbar_border": "#cfe2f3", "selection": "#2c525b", "accent": "#5d37d9"},
    "arctic": {"header": "#2f6f8f", "border": "#b7e6ff", "background": "#061522", "panel": "#0c2536", "scrollbar_border": "#d7f3ff", "selection": "#1f6b87", "accent": "#59d8ff"},
    "royal": {"header": "#3b2e8f", "border": "#6f5ee8", "background": "#05091f", "panel": "#0b1233", "scrollbar_border": "#cfe2f3", "selection": "#2c2e72", "accent": "#7b61ff"},
    "graphite": {"header": "#4b5563", "border": "#8a94a6", "background": "#0b0f14", "panel": "#151b22", "scrollbar_border": "#d1d5db", "selection": "#374151", "accent": "#9ca3af"},
    "aurora": {"header": "#247a6b", "border": "#66f06f", "background": "#041719", "panel": "#082529", "scrollbar_border": "#c6fff4", "selection": "#145c5d", "accent": "#36e0b5"},
    "neon": {"header": "#9d00ff", "border": "#00f5ff", "background": "#050010", "panel": "#130023", "scrollbar_border": "#e6fbff", "selection": "#1f0a3d", "accent": "#00f5ff"},
    "sunset": {"header": "#c05621", "border": "#ffb703", "background": "#190b16", "panel": "#2a1021", "scrollbar_border": "#ffe8b3", "selection": "#6d2f3b", "accent": "#ff6b35"},
}


def _get_subssupportpro_theme_key():
    try:
        theme_key = config.plugins.subtitlesSupportPro.theme.value
        if theme_key in _SUBSSUPPORTPRO_THEMES:
            return theme_key
    except Exception:
        pass
    return "ember"


def _apply_subssupportpro_version(skin_text):
    if not skin_text:
        return skin_text
    try:
        version_text = "SubsSupportPro %s" % SUBSSUPPORTPRO_VER
    except Exception:
        version_text = "SubsSupportPro 1.0.0"
    return skin_text.replace("SubsSupportPro __SUBSSUPPORTPRO_VERSION__", version_text).replace("SubsSupportPro 1.0.0", version_text)


def _apply_subssupportpro_theme(skin_text):
    if not skin_text:
        return skin_text
    theme = _SUBSSUPPORTPRO_THEMES.get(
        _get_subssupportpro_theme_key(), _SUBSSUPPORTPRO_THEMES["ember"])
    themed_skin = skin_text
    for base_color, role in _THEME_COLOR_ROLES:
        replacement = theme.get(role, base_color)
        themed_skin = themed_skin.replace(base_color, replacement)
        themed_skin = themed_skin.replace(base_color.upper(), replacement)
    return themed_skin


_DETECTED_DISTRO = None
_IS_DREAMOS_IMAGE = None

# DreamOS / VTi (DMM based) images use a different skin engine and do not
# implement the modern OpenSource scrollbar attributes.
_DREAMOS_MARKERS = (
    "/usr/bin/apt-get",
    "/var/lib/dpkg/status",
    "/etc/vtiversion.info",
)

_SCROLLBAR_ATTR_RE = re.compile(r'(?i)\s+scrollbar[A-Za-z]*\s*=\s*"[^"]*"')
_SCROLLBAR_MODE_RE = re.compile(r'(?i)\bscrollbarMode\s*=\s*"([^"]*)"')
_SCROLLBAR_WIDTH_RE = re.compile(r'(?i)\bscrollbarWidth\s*=\s*"([^"]*)"')
_WIDGET_TAG_RE = re.compile(r'(?i)<widget\b[^>]*>')


def is_dreamos_image():
    """Return True on DreamOS / VTi based images (cached)."""
    global _IS_DREAMOS_IMAGE
    if _IS_DREAMOS_IMAGE is None:
        try:
            _IS_DREAMOS_IMAGE = any(
                os.path.exists(path) for path in _DREAMOS_MARKERS)
        except Exception:
            _IS_DREAMOS_IMAGE = False
    return _IS_DREAMOS_IMAGE


def get_image_distro():
    """Identify the running Enigma2 image/distribution (cached)."""
    global _DETECTED_DISTRO
    if _DETECTED_DISTRO is not None:
        return _DETECTED_DISTRO

    distro = ""

    # 1. Try BoxInfo (standard on OE-A, OpenATV, OpenViX, OpenBH, etc.)
    try:
        from Components.SystemInfo import BoxInfo
        for key in ("displaydistro", "distro", "image", "imagedistro"):
            try:
                val = BoxInfo.getItem(key)
            except Exception:
                val = None
            if val:
                distro = str(val).strip().lower()
                break
    except Exception:
        pass

    # 2. Try Components.About
    if not distro:
        try:
            from Components.About import about
            for fn in ("getImageDistro", "getImageTypeString"):
                if hasattr(about, fn):
                    try:
                        val = getattr(about, fn)()
                    except Exception:
                        val = None
                    if val:
                        distro = str(val).strip().lower()
                        break
        except Exception:
            pass

    # 3. Check /etc/issue
    if not distro and os.path.exists("/etc/issue"):
        try:
            with open("/etc/issue", "r") as f:
                content = f.read().lower()
                for d in ("openbh", "openvix", "blackhole", "openatv", "egami",
                          "openpli", "pure2", "openhdf", "teamblue", "openspa",
                          "opendroid", "opennfr", "hdmu", "vti", "dreamos",
                          "newnigma", "merlin", "oozoon", "gemini"):
                    if d in content:
                        distro = d
                        break
        except Exception:
            pass

    # 4. Check /etc/image-version
    if not distro and os.path.exists("/etc/image-version"):
        try:
            with open("/etc/image-version", "r") as f:
                for line in f:
                    line_lower = line.lower()
                    if line_lower.startswith("distro=") or line_lower.startswith("image="):
                        distro = line.split("=", 1)[1].strip().lower()
                        break
        except Exception:
            pass

    # 5. Check /etc/os-release
    if not distro and os.path.exists("/etc/os-release"):
        try:
            with open("/etc/os-release", "r") as f:
                for line in f:
                    line_lower = line.lower()
                    if line_lower.startswith("id=") or line_lower.startswith("name="):
                        distro = line.split("=", 1)[1].strip().strip('"').lower()
                        break
        except Exception:
            pass

    if not distro:
        distro = "openatv"

    _DETECTED_DISTRO = distro
    print("[SubsSupportPro] Detected Enigma2 image distro: '{0}'".format(_DETECTED_DISTRO))
    return _DETECTED_DISTRO


def get_default_scrollbar_width():
    """Scrollbar width matching the resolution used by the bundled skins."""
    try:
        width = getDesktopSize()[0]
    except Exception:
        width = 1920
    if width >= 3840:
        return 20
    if width >= 2560:
        return 13
    if width >= 1920:
        return 10
    return 7


def _get_skin_attribute_parser():
    try:
        import skin
        return getattr(skin, "AttributeParser", None)
    except Exception:
        return None


def get_scrollbar_attributes(width=None, color=None, bg_color=None, border_color=None):
    """
    Build the scrollbar style attributes supported by the running image.

    The returned string does NOT contain scrollbarMode; callers keep the
    widget's own mode.

    - DreamOS / VTi: returns "" so the native default scrollbar is used.
    - OpenViX / OpenBH: scrollbarWidth, scrollbarSliderForegroundColor,
      scrollbarSliderBorderColor, scrollbarSliderBorderWidth.
    - OpenATV / modern OE-A: scrollbarRadius, scrollbarForegroundColor,
      scrollbarBackgroundColor, scrollbarBorderColor, scrollbarBorderWidth.
    """
    if is_dreamos_image():
        # DreamOS/VTi: keep the image default scrollbar untouched.
        return ""

    if not width:
        width = get_default_scrollbar_width()
    try:
        width = int(width)
    except Exception:
        width = get_default_scrollbar_width()

    color = color or "#cfe2f3"
    bg_color = bg_color or "#0a1b2d"
    border_color = border_color or color
    border_width = 1
    radius = max(2, width // 2)

    distro = get_image_distro()
    is_vix_or_bh = any(x in distro for x in ("openvix", "vix", "openbh", "blackhole"))

    ap = _get_skin_attribute_parser()
    has_radius = bool(ap) and hasattr(ap, "scrollbarRadius")
    has_fg_color = bool(ap) and hasattr(ap, "scrollbarForegroundColor")
    has_slider_fg = bool(ap) and hasattr(ap, "scrollbarSliderForegroundColor")
    has_bg_color = bool(ap) and hasattr(ap, "scrollbarBackgroundColor")
    has_border_color = bool(ap) and hasattr(ap, "scrollbarBorderColor")
    has_slider_border = bool(ap) and hasattr(ap, "scrollbarSliderBorderColor")
    has_border_w = bool(ap) and hasattr(ap, "scrollbarBorderWidth")
    has_slider_border_w = bool(ap) and hasattr(ap, "scrollbarSliderBorderWidth")

    # OpenViX and OpenBH style
    if is_vix_or_bh or (ap and not has_radius and has_slider_fg):
        attrs = [
            'scrollbarWidth="{0}"'.format(width),
            'scrollbarSliderForegroundColor="{0}"'.format(color),
            'scrollbarSliderBorderColor="{0}"'.format(border_color),
            'scrollbarSliderBorderWidth="{0}"'.format(border_width),
        ]
        return " ".join(attrs)

    # OpenATV and other modern skin engines
    attrs = ['scrollbarWidth="{0}"'.format(width)]
    if has_radius or ap is None:
        attrs.append('scrollbarRadius="{0}"'.format(radius))
    if has_fg_color or ap is None:
        attrs.append('scrollbarForegroundColor="{0}"'.format(color))
    elif has_slider_fg:
        attrs.append('scrollbarSliderForegroundColor="{0}"'.format(color))
    if has_bg_color or ap is None:
        attrs.append('scrollbarBackgroundColor="{0}"'.format(bg_color))
    if has_border_color or ap is None:
        attrs.append('scrollbarBorderColor="{0}"'.format(border_color))
    elif has_slider_border:
        attrs.append('scrollbarSliderBorderColor="{0}"'.format(border_color))
    if has_border_w or ap is None:
        attrs.append('scrollbarBorderWidth="{0}"'.format(border_width))
    elif has_slider_border_w:
        attrs.append('scrollbarSliderBorderWidth="{0}"'.format(border_width))

    return " ".join(attrs)


def _adapt_scrollbar_tag(tag, theme):
    """Rewrite the scrollbar attributes of a single widget tag."""
    if not _SCROLLBAR_ATTR_RE.search(tag):
        return tag

    mode_match = _SCROLLBAR_MODE_RE.search(tag)
    width_match = _SCROLLBAR_WIDTH_RE.search(tag)
    mode = mode_match.group(1) if mode_match else "showOnDemand"
    width = None
    if width_match:
        try:
            width = int(width_match.group(1))
        except Exception:
            width = None

    # Drop every scrollbar attribute, then rebuild them for this image.
    tag = _SCROLLBAR_ATTR_RE.sub('', tag)

    attrs = ['scrollbarMode="{0}"'.format(mode)]
    style = get_scrollbar_attributes(
        width,
        theme.get("accent"),
        theme.get("panel"),
        theme.get("scrollbar_border"),
    )
    if style:
        attrs.append(style)
    insertion = " " + " ".join(attrs)

    if tag.endswith("/>"):
        return tag[:-2].rstrip() + insertion + " />"
    return tag[:-1].rstrip() + insertion + ">"


def _apply_scrollbar_attributes(skin_text):
    """
    Adapt all scrollbar attributes of the generated skin to the running image.

    DreamOS/VTi get their native (default) scrollbar, OpenSource images get the
    attribute set actually implemented by their skin.AttributeParser.
    """
    if not skin_text:
        return skin_text

    try:
        theme = _SUBSSUPPORTPRO_THEMES.get(
            _get_subssupportpro_theme_key(), _SUBSSUPPORTPRO_THEMES["ember"])
        return _WIDGET_TAG_RE.sub(
            lambda match: _adapt_scrollbar_tag(match.group(0), theme), skin_text)
    except Exception as e:
        import logging
        logging.getLogger("SubsSupportPro").error(
            "Scrollbar adaptation failed: %s", str(e))
        return skin_text


def _sanitize_skin_for_dreamos(skin_text):
    """Strips OpenSource-specific skin attributes so DreamOS and VTI don't crash."""
    if not skin_text:
        return skin_text

    try:
        # 1. DreamOS / VTi detection (cached, shared with the scrollbar logic)
        if not is_dreamos_image():
            # Modern OpenSource image (OpenATV, OpenPLi, OpenViX, ...)
            return skin_text

        # 2. Aggressively strip ALL unsupported DreamOS/VTI skin attributes globally
        unsupported_attributes = [
            r'borderColor',
            r'borderWidth',
            r'cornerRadius',
            r'itemCornerRadius',
            r'itemCornerRadiusSelected',
            r'scrollbarWidth'
        ]

        for attr in unsupported_attributes:
            skin_text = re.sub(r'(?i)\s+' + attr +
                               r'\s*=\s*"[^"]*"', '', skin_text)

        # 3. Strip BT_SCALE flag completely
        skin_text = re.sub(r',\s*flags\s*=\s*BT_SCALE', '', skin_text)

        # 4. Catch-all: Replace any remaining BT_SCALE mentions with 0
        skin_text = re.sub(r'\bBT_SCALE\b', '0', skin_text)

        # 5. Strip 'font' and 'itemHeight' attributes ONLY from Listbox widgets
        def strip_listbox_attrs(match):
            tag = match.group(0)
            tag = re.sub(r'(?i)\s+font="[^"]*"', '', tag)
            tag = re.sub(r'(?i)\s+itemHeight="[^"]*"', '', tag)
            return tag

        skin_text = re.sub(
            r'(?i)<widget[^>]+name="(?:config|providers|list|menuList|menu_list|subfile_list|file_list|search_info|subtitles|streams|context_menu|suggestionslist)"[^>]*>', strip_listbox_attrs, skin_text)
        skin_text = re.sub(
            r'(?i)<widget[^>]+render="Listbox"[^>]*>', strip_listbox_attrs, skin_text)

        # 6. Strip scrollbar attributes ONLY from ScrollLabel widgets (text/logtext)
        def strip_scrolllabel_attrs(match):
            tag = match.group(0)
            tag = re.sub(r'(?i)\s+scrollbarMode="[^"]*"', '', tag)
            tag = re.sub(r'(?i)\s+scrollbarWidth="[^"]*"', '', tag)
            return tag

        skin_text = re.sub(
            r'(?i)<widget[^>]+name="(?:text|logtext)"[^>]*>', strip_scrolllabel_attrs, skin_text)

    except Exception as e:
        import logging
        logging.getLogger("SubsSupportPro").error(
            "Skin sanitizer failed: %s", str(e))

    return skin_text


def load_subskin(skin_id, default=None):
    global _SUBSKINS_CACHE
    if _SUBSKINS_CACHE is None:
        _SUBSKINS_CACHE = {}
        if os.path.exists(_SUBSKINS_PATH):
            root = ET.parse(_SUBSKINS_PATH).getroot()
            for node in root.findall("skin"):
                sid = node.get("id")
                _SUBSKINS_CACHE[sid] = (node.text or "").strip()

    raw_skin = _SUBSKINS_CACHE.get(skin_id, default)

    # 1. Apply Themes
    themed_skin = _apply_subssupportpro_theme(raw_skin)
    # 2. Apply Version strings
    versioned_skin = _apply_subssupportpro_version(themed_skin)
    # 3. Adapt scrollbar attributes to the running image (DreamOS keeps defaults)
    scrollbar_skin = _apply_scrollbar_attributes(versioned_skin)
    # 4. Sanitize for OS Compatibility
    final_skin = _sanitize_skin_for_dreamos(scrollbar_skin)

    return final_skin


def getDesktopSize():
    try:

        size = getDesktop(0).size()
        return (size.width(), size.height())
    except Exception:
        return (1280, 720)


def isHD():
    try:

        return getDesktop(0).size().width() < 1920
    except Exception:
        return True


def isFullHD():
    try:

        width = getDesktop(0).size().width()
        # Ensure FHD triggers only between 1920 and 2560
        return width >= 1920 and width < 2560
    except Exception:
        return False


def is2K():
    try:

        width = getDesktop(0).size().width()
        # 2K/WQHD triggers from 2560 up to 3840
        return width >= 2560 and width < 3840
    except Exception:
        return False


def is4K():
    try:

        width = getDesktop(0).size().width()
        return width >= 3840
    except Exception:
        return False


class MyConfigList(ConfigList):
    def __init__(self, list, session, enabled=True):
        self.enabled = enabled
        ConfigList.__init__(self, list, session)

    def enableList(self):
        self.enabled = True
        self.instance.setSelectionEnable(True)
        self.selectionChanged()

    def disableList(self):
        self.instance.setSelectionEnable(False)
        if isinstance(self.current, tuple) and len(self.current) >= 2:
            self.current[1].onDeselect(self.session)
        self.enabled = False

    def selectionChanged(self):
        if self.enabled:
            return ConfigList.selectionChanged(self)

    def postWidgetCreate(self, instance):
        if not self.enabled:
            instance.setSelectionEnable(False)
        ConfigList.postWidgetCreate(self, instance)


class SubsProLanguageSelection(Screen):
    # (Keep the hardcoded skin attribute here as a safe fallback)
    skin = """
    <screen name="SubsProLanguageSelection" position="center,center" size="380,400" title="Language selection" zPosition="3">
        <widget source="languages" render="Listbox" position="0,0" size="380,400" scrollbarMode="showOnDemand">
            <convert type="TemplatedMultiContent">
                {"template": [
                        MultiContentEntryText(pos = (80, 10), size = (200, 50), flags = RT_HALIGN_LEFT, text = 1),
                        MultiContentEntryPixmap(pos = (10, 5), size = (32, 32), png = 2),
                    ],
                 "fonts": [gFont("Regular", 20)],
                 "itemHeight": 50
                }
            </convert>
        </widget>
    </screen>
    """

    LANGUAGE_LIST = []

    def __init__(self, session, currentLanguage):
        try:
            if is4K():
                skin_id = "SubsProLanguageSelection_4k"
            elif is2K():
                skin_id = "SubsProLanguageSelection_2k"
            elif isFullHD():
                skin_id = "SubsProLanguageSelection_fhd"
            else:
                skin_id = "SubsProLanguageSelection_hd"

            # --- THE FIX: Actually load the skin using the ID ---
            self.skin = load_subskin(
                skin_id, default=SubsProLanguageSelection.skin)

        except Exception:
            pass

        Screen.__init__(self, session)
        self.oldActiveLanguage = currentLanguage
        self["languages"] = List([])
        try:
            self["title"] = Label(_("Language selection"))
            self["help_text"] = Label(_("OK: Select language  |  Red: Cancel"))
            self["key_red"] = Label(_("Cancel"))
            self["key_green"] = Label(_("Select"))
        except Exception:
            pass
        self["actions"] = ActionMap(["OkCancelActions", "ColorActions"],
                                    {
            "ok": self.save,
            "green": self.save,
            "red": self.cancel,
            "cancel": self.cancel,
        }, -1)
        self.updateList()
        self.onLayoutFinish.append(self.selectActiveLanguage)

    def selectActiveLanguage(self):
        self.setTitle(_("Language selection"))
        pos = 0
        for pos, x in enumerate(self['languages'].list):
            if x[0] == self.oldActiveLanguage or str(x[0])[:2] == self.oldActiveLanguage:
                self["languages"].index = pos
                break

    def updateLanguageList(self):
        languageList = list(language.getLanguageList())
        # Normalize display names for Albanian, Croatian, and Serbian if already present
        # from the image's language list so users can easily find them by English or native name.
        preferred_names = {
            "sq": "Albanian (Shqip)",
            "hr": "Croatian (Hrvatski)",
            "sr": "Serbian (Srpski)",
        }
        seen_codes = set()
        normalized_list = []
        for idx, info in languageList:
            code = str(idx)[:2].lower()
            if code in preferred_names:
                if code in seen_codes:
                    continue
                seen_codes.add(code)
                country = info[2] if len(info) > 2 else code.upper()
                normalized_list.append((idx, (preferred_names[code], code, country)))
            else:
                normalized_list.append((idx, info))
        languageList = normalized_list
        languageCountryList = [x[0] for x in languageList]
        existing_lang_codes = set(str(x[0])[:2].lower() for x in languageList)

        for lang in [("Albanian (Shqip)", "sq", "AL"),
                     ("Arabic", "ar", "AE"),
                     ("Български", "bg", "BG"),
                     ("Català", "ca", "AD"),
                     ("Česky", "cs", "CZ"),
                     ("Croatian (Hrvatski)", "hr", "HR"),
                     ("Dansk", "da", "DK"),
                     ("Deutsch", "de", "DE"),
                     ("Ελληνικά", "el", "GR"),
                     ("English", "en", "EN"),
                     ("English Australia", "en", "AU"),
                     ("English United Kingdom", "en", "UK"),
                     ("English United States", "en", "US"),
                     ("Español", "es", "ES"),
                     ("Eesti", "et", "EE"),
                     ("Persian", "fa", "IR"),
                     ("Suomi", "fi", "FI"),
                     ("Français", "fr", "FR"),
                     ("Frysk", "fy", "NL"),
                     ("Hebrew", "he", "IL"),
                     ("Bosanski", "bs", "BS"),
                     ("Magyar", "hu", "HU"),
                     ("Indonesian", "id", "ID"),
                     ("Hindi", "hi", "IN"),
                     ("Íslenska", "is", "IS"),
                     ("Italiano", "it", "IT"),
                     ("Kurdish", "ku", "KU"),
                     ("Lietuvių", "lt", "LT"),
                     ("Latviešu", "lv", "LV"),
                     ("Nepali", "ne", "NP"),
                     ("Nederlands", "nl", "NL"),
                     ("Norsk Bokmål", "nb", "NO"),
                     ("Norsk", "no", "NO"),
                     ("Polski", "pl", "PL"),
                     ("Português", "pt", "PT"),
                     ("Português do Brasil", "pt", "BR"),
                     ("Romanian", "ro", "RO"),
                     ("Русский", "ru", "RU"),
                     ("Serbian (Srpski)", "sr", "RS"),
                     ("Slovensky", "sk", "SK"),
                     ("Slovenščina", "sl", "SI"),
                     ("Svenska", "sv", "SE"),
                     ("ภาษาไทย", "th", "TH"),
                     ("Türkçe", "tr", "TR"),
                     ("Ukrainian", "uk", "UA"),
                     ("Vietnamese", "vi", "VN"),
                     ("Chinese Simplified", "zh", "CN"),
                     ("Chinese Hong Kong", "zh", "HK")]:
            lang_key = str(lang[1] + "_" + lang[2])
            if lang[1].lower() in preferred_names and lang[1].lower() in existing_lang_codes:
                continue
            if lang_key not in languageCountryList:
                print('adding', lang)
                languageList.append((lang_key, lang))
                languageCountryList.append(lang_key)
                existing_lang_codes.add(lang[1].lower())
        SubsProLanguageSelection.LANGUAGE_LIST = languageList

    def getLanguageList(self):
        if len(SubsProLanguageSelection.LANGUAGE_LIST) == 0:
            self.updateLanguageList()
        return SubsProLanguageSelection.LANGUAGE_LIST

    def updateList(self):
        languageList = self.getLanguageList()
        if not languageList:  # no language available => display only english
            list = [LanguageEntryComponent("en", "English", "en_EN")]
        else:
            list = [LanguageEntryComponent(file=_getSubsProLanguageFlag(
                x[0], x[1]), name=x[1][0], index=x[0]) for x in languageList]
        self["languages"].list = list

    def save(self):
        self.close(self['languages'].list[self['languages'].index][0][:2])

    def cancel(self):
        self.close()


class ConfigFinalText(ConfigText):
    def __init__(self, default="", visible_width=60):
        ConfigText.__init__(self, default, fixed_size=True,
                            visible_width=visible_width)

    def handleKey(self, key, callback=None):
        pass

    def getValue(self):
        return ConfigText.getValue(self)

    def setValue(self, val):
        ConfigText.setValue(self, val)

    def getMulti(self, selected):
        return ConfigText.getMulti(self, selected)

    def onSelect(self, session):
        self.allmarked = (self.value != "")


class Captcha(object):
    def __init__(self, session, captchaCB, imagePath, destPath='/tmp/captcha.png'):
        self.session = session
        self.captchaCB = captchaCB
        self.destPath = destPath.encode('utf-8') if six.PY2 else destPath
        imagePath = imagePath.encode('utf-8') if six.PY2 else imagePath

        if os.path.isfile(imagePath):
            self.openCaptchaDialog(imagePath)
        else:
            downloadPage(imagePath, destPath).addCallback(
                self.downloadCaptchaSuccess).addErrback(self.downloadCaptchaError)

    def openCaptchaDialog(self, captchaPath):
        self.session.openWithCallback(
            self.captchaCB, CaptchaDialog, captchaPath)

    def downloadCaptchaSuccess(self, txt=""):
        print("[Captcha] downloaded successfully:")
        self.openCaptchaDialog(self.dest)

    def downloadCaptchaError(self, err):
        print("[Captcha] download error:", err)
        self.captchaCB('')


class CaptchaDialog(VirtualKeyBoard):
    skin = """
    <screen name="CaptchDialog" position="center,center" size="560,460" zPosition="99" title="Virtual keyboard">
        <ePixmap pixmap="skin_default/vkey_text.png" position="9,165" zPosition="-4" size="542,52" alphatest="on" />
        <widget source="country" render="Pixmap" position="490,0" size="60,40" alphatest="on" borderWidth="2" borderColor="yellow" >
            <convert type="ValueToPixmap">LanguageCode</convert>
        </widget>
        <widget name="header" position="10,10" size="500,20" font="Regular;20" transparent="1" noWrap="1" />
        <widget name="captcha" position="10, 50" size ="540,110" alphatest="blend" zPosition="-1" />
        <widget name="text" position="12,165" size="536,46" font="Regular;46" transparent="1" noWrap="1" halign="right" />
        <widget name="list" position="10,220" size="540,225" selectionDisabled="1" transparent="1" />
    </screen>
    """

    def __init__(self, session, captcha_file):
        VirtualKeyBoard.__init__(self, session, _('Type text of picture'))
        self["captcha"] = Pixmap()
        self.Scale = AVSwitch().getFramebufferScale()
        self.picPath = captcha_file
        self.picLoad = ePicLoad()
        self.picLoad_conn = eConnectCallback(
            self.picLoad.PictureData, self.decodePicture)
        self.onLayoutFinish.append(self.showPicture)
        self.onClose.append(self.__onClose)

    def showPicture(self):
        self.picLoad.setPara([self["captcha"].instance.size().width(), self["captcha"].instance.size(
        ).height(), self.Scale[0], self.Scale[1], 0, 1, "#002C2C39"])
        self.picLoad.startDecode(self.picPath)

    def decodePicture(self, PicInfo=""):
        ptr = self.picLoad.getData()
        self["captcha"].instance.setPixmap(ptr)

    def showPic(self, picInfo=""):
        ptr = self.picLoad.getData()
        if ptr is not None:
            self["captcha"].instance.setPixmap(ptr.__deref__())
            self["captcha"].show()

    def __onClose(self):
        del self.picLoad_conn
        del self.picLoad


class DelayMessageBox(MessageBox):
    def __init__(self, session, seconds, message):
        MessageBox.__init__(self, session, message, type=MessageBox.TYPE_INFO,
                            timeout=seconds, close_on_any_key=False, enable_input=False)
        self.skinName = "MessageBox"


def messageCB(text):
    print(text.encode('utf-8') if six.PY2 else text)


class E2SettingsProvider(dict):
    def __init__(self, providerName, configSubSection, defaults):
        providerName = providerName.replace('.', '_')
        self.__providerName = providerName
        setattr(configSubSection, providerName, ConfigSubsection())
        self.__rootConfigListEntry = getattr(configSubSection, providerName)
        self.__defaults = defaults
        self.createSettings()

    def __repr__(self):
        return '[E2SettingsProvider-%s]' % self.__providerName.encode('utf-8') if six.PY2 else self.__providerName

    def __setitem__(self, key, value):
        self.setSetting(key, value)

    def __getitem__(self, key):
        return self.getSetting(key)

    def update(self, *args, **kwargs):
        if args:
            if len(args) > 1:
                raise TypeError("update expected at most 1 arguments, "
                                "got %d" % len(args))
            other = dict(args[0])
            for key in other:
                self[key] = other[key]
        for key in kwargs:
            self[key] = kwargs[key]

    def setdefault(self, key, value=None):
        if key not in self:
            self[key] = value
        return self[key]

    def getSettingsDict(self):
        return dict((key, self.getConfigEntry(key).value) for key in self.__defaults.keys())

    def createSettings(self):
        for name, value in six.iteritems(self.__defaults):
            type = value['type']
            default = value['default']
            self.createConfigEntry(name, type, default)

    def createConfigEntry(self, name, type, default, *args, **kwargs):
        if type == 'text':
            setattr(self.__rootConfigListEntry, name,
                    ConfigText(default=default, fixed_size=False))
        elif type == 'directory':
            setattr(self.__rootConfigListEntry, name,
                    ConfigDirectory(default=default))
        elif type == 'yesno':
            setattr(self.__rootConfigListEntry, name,
                    ConfigYesNo(default=default))
        elif type == 'password':
            setattr(self.__rootConfigListEntry, name,
                    ConfigPassword(default=default))
        else:
            print(repr(self), 'cannot create entry of unknown type:', type)

    def getConfigEntry(self, key):
        try:
            return getattr(self.__rootConfigListEntry, key)
        except Exception:
            return None

    def getE2Settings(self):
        settingList = []
        sortList = self.__defaults.items()
        sortedList = sorted(sortList, key=lambda x: x[1]['pos'])
        for name, value in sortedList:
            settingList.append(getConfigListEntry(
                value['label'], self.getConfigEntry(name)))
        return settingList

    def getSetting(self, key):
        try:
            return self.getConfigEntry(key).value
        except Exception as e:
            print(repr(self), e, 'returning empty string for key:', key)
            return ""

    def setSetting(self, key, val):
        try:
            self.getConfigEntry(key).value = val
        except Exception as e:
            print(repr(self), e, 'cannot set setting:', key, ':', val)


def unrar(rarPath, destDir, successCB, errorCB):
    def rarSubNameCB(result, retval, extra_args):
        if retval == 0:
            print('[Unrar] getting rar sub name', result)
            rarSubNames = result.split('\n')
            rarPath = extra_args[0]
            destDir = extra_args[1]
            try:
                for subName in rarSubNames:
                    os.unlink(os.path.join(destDir, subName))
            except OSError as e:
                print(e)
            # unrar needs rar Extension?
            if os.path.splitext(rarPath)[1] != '.rar':
                oldRarPath = rarPath
                rarPath = os.path.splitext(rarPath)[0] + '.rar'
                shutil.move(oldRarPath, rarPath)
            cmdRarUnpack = 'unrar e "%s" %s' % (rarPath, destDir)
            Console().ePopen(toString(cmdRarUnpack), rarUnpackCB, (tuple(rarSubNames),))
        else:
            try:
                os.unlink(extra_args[0])
            except OSError:
                pass
            print('[Unrar] problem when getting rar sub name:', result)
            errorCB(_("unpack error: cannot get subname"))

    def rarUnpackCB(result, retval, extra_args):
        if retval == 0:
            print('[Unrar] successfully unpacked rar archive')
            result = []
            rarSubNames = extra_args[0]
            for subName in rarSubNames:
                result.append(os.path.join(destDir, subName))
            successCB(result)
        else:
            print('[Unrar] problem when unpacking rar archive', result)
            try:
                os.unlink(extra_args[0])
            except OSError:
                pass
            errorCB(_("unpack error: cannot open archive"))

    cmdRarSubName = 'unrar lb "%s"' % rarPath
    extraArgs = (rarPath, destDir)
    Console().ePopen(toString(cmdRarSubName), rarSubNameCB, extraArgs)


class fps_float(float):
    def __eq__(self, other):
        return "%.3f" % self == "%.3f" % other

    def __str__(self):
        return "%.3f" % (self)


def getFps(session, validOnly=False):
    from enigma import iServiceInformation  # type: ignore
    service = session.nav.getCurrentService()
    info = service and service.info()
    if not info:
        return None
    fps = info.getInfo(iServiceInformation.sFrameRate)
    if fps > 0:
        fps = fps_float("%.3f" % (fps / float(1000)))
        if validOnly:
            validFps = min([23.976, 23.98, 24.0, 25.0, 29.97,
                           30.0], key=lambda x: abs(x - fps))
            if fps != validFps and abs(fps - validFps) > 0.01:
                print("[getFps] unsupported fps: %.4f!" % (fps))
                return None
            return fps_float(validFps)
        return fps_float(fps)
    return None


FONTS = {}


def getFonts():
    if len(FONTS) > 0:
        return FONTS.keys()

    allFonts = []

    # 1) System fonts (existing logic)
    fontDir = eEnv.resolve("${datadir}/fonts/")
    print('[getFonts] fontDir: %s' % fontDir)

    if os.path.isdir(fontDir):
        for font in os.listdir(fontDir):
            fontPath = os.path.join(fontDir, font)
            if os.path.isdir(fontPath):
                for f in os.listdir(fontPath):
                    if f.lower().endswith(".ttf"):
                        allFonts.append(os.path.join(fontPath, f))
            elif fontPath.lower().endswith(".ttf"):
                allFonts.append(fontPath)

    # 2) Plugin fonts (SubsSupport only) -> register with prefix to avoid clashes
    pluginFontDir = "/usr/lib/enigma2/python/Plugins/Extensions/SubsSupportPro/fonts/"
    if os.path.isdir(pluginFontDir):
        for f in os.listdir(pluginFontDir):
            if f.lower().endswith((".ttf", ".otf")):
                allFonts.append(os.path.join(pluginFontDir, f))

    # Skin font name mapping (existing logic)
    skinFiles = ["skin_default.xml", "skin_subtitles.xml", "skin_user.xml"]
    fonts = {}
    for skinFile in skinFiles:
        skinPath = resolveFilename(SCOPE_SKIN, skinFile)
        if fileExists(skinPath):
            try:
                skin = xml.etree.cElementTree.parse(skinPath).getroot()
            except Exception as e:
                print(e)
                continue
            for c in skin.findall("fonts"):
                for font in c.findall("font"):
                    get_attr = font.attrib.get
                    filename = get_attr("filename", "")
                    name = get_attr("name", "Regular")
                    fonts[filename] = name
                    print('[getFonts] find font %s in %s' % (name, skinFile))

    # Register fonts
    for fontFilepath in allFonts:
        fontFilename = os.path.basename(fontFilepath)

        # If font comes from plugin folder -> force prefixed name
        if fontFilepath.startswith(pluginFontDir):
            base = os.path.splitext(fontFilename)[0]
            fontName = "SS_" + base
            addFont(fontFilepath, fontName, 100, False)
            FONTS[fontName] = fontFilepath
            continue

        # Existing behavior for system fonts
        if fontFilename not in fonts.keys():
            fontName = os.path.splitext(fontFilename)[0]
            addFont(fontFilepath, fontName, 100, False)
            FONTS[fontName] = fontFilepath
        else:
            FONTS[fonts[fontFilename]] = fontFilename

    if "Regular" not in FONTS:
        FONTS["Regular"] = ""

    return FONTS.keys()


_FONT_ARABIC_CACHE = {}


def _resolveFontFilePath(fontName):
    if not fontName:
        return None
    if not FONTS:
        getFonts()
    fontPath = FONTS.get(fontName)
    if not fontPath:
        return None
    if os.path.isfile(fontPath):
        return fontPath
    try:
        sysPath = os.path.join(eEnv.resolve("${datadir}/fonts/"), fontPath)
        if os.path.isfile(sysPath):
            return sysPath
    except Exception:
        pass
    return None


def fontHasArabicGlyphs(fontPath):
    """Return True if a TTF/OTF file contains Unicode Arabic glyphs (0x0600-0x06FF or 0xFE70-0xFEFF)."""
    if not fontPath or not os.path.isfile(fontPath):
        return False
    if fontPath in _FONT_ARABIC_CACHE:
        return _FONT_ARABIC_CACHE[fontPath]
    has_arabic = False
    try:
        with open(fontPath, "rb") as f:
            data = f.read()
        if len(data) >= 12:
            num_tables = struct.unpack(">H", data[4:6])[0]
            cmap_off = None
            for i in range(num_tables):
                off = 12 + i * 16
                if off + 16 > len(data):
                    break
                tag, _csum, toff, _tlen = struct.unpack(">4sIII", data[off:off + 16])
                if tag == b"cmap":
                    cmap_off = toff
                    break
            if cmap_off is not None and cmap_off + 4 <= len(data):
                _ver, num_sub = struct.unpack(">HH", data[cmap_off:cmap_off + 4])
                for i in range(num_sub):
                    soff = cmap_off + 4 + i * 8
                    if soff + 8 > len(data):
                        break
                    _pid, _eid, sub_off = struct.unpack(">HHI", data[soff:soff + 8])
                    st = cmap_off + sub_off
                    if st + 8 > len(data):
                        continue
                    fmt = struct.unpack(">H", data[st:st + 2])[0]
                    if fmt == 4:
                        _length, _lang, segCountX2 = struct.unpack(">HHH", data[st + 2:st + 8])
                        segCount = segCountX2 // 2
                        end_start = st + 14
                        start_start = st + 16 + segCountX2
                        if start_start + segCountX2 > len(data):
                            continue
                        end_codes = struct.unpack(">" + "H" * segCount, data[end_start:end_start + segCountX2])
                        start_codes = struct.unpack(">" + "H" * segCount, data[start_start:start_start + segCountX2])
                        for s_cp, e_cp in zip(start_codes, end_codes):
                            if s_cp == 0xFFFF:
                                continue
                            if (s_cp <= 0x06FF and e_cp >= 0x0600) or (s_cp <= 0xFEFF and e_cp >= 0xFE70):
                                has_arabic = True
                                break
                    if has_arabic:
                        break
    except Exception:
        has_arabic = False
    _FONT_ARABIC_CACHE[fontPath] = has_arabic
    return has_arabic


def restoreArabicSaviorFont():
    """Restore ArabicSavior's global replacement font if ArabicSavior is installed and active."""
    try:
        ar_cfg = getattr(config, "ArabicSavior", None)
        if ar_cfg is not None and getattr(ar_cfg, "active", None) and ar_cfg.active.value:
            font_path = ar_cfg.fonts.value
            if font_path and os.path.isfile(font_path):
                scale = int(ar_cfg.font_scale.value)
                addFont(font_path, "ArabicFont", scale, 1)
                return True
    except Exception:
        pass
    return False


def applySubtitleArabicReplacementFont(fontName):
    """If the selected subtitle font contains Unicode Arabic glyphs, register it as
    the active replacement font so ArabicSavior does not override it during playback.
    Otherwise restore ArabicSavior so Latin-only fonts still render Arabic cleanly."""
    try:
        fontPath = _resolveFontFilePath(fontName)
        if fontPath and fontHasArabicGlyphs(fontPath):
            addFont(fontPath, fontName, 100, 1)
            return True
    except Exception:
        pass
    restoreArabicSaviorFont()
    return False


class BaseProMenuScreen(Screen, ConfigListScreen):
    def __init__(self, session, title):
        try:
            if is4K():
                skin_id = "BaseProMenuScreen_4k"
            elif is2K():
                skin_id = "BaseProMenuScreen_2k"
            elif isFullHD():
                skin_id = "BaseProMenuScreen_fhd"
            else:
                skin_id = "BaseProMenuScreen_hd"
            self.skin = load_subskin(skin_id)
        except Exception:
            pass

        Screen.__init__(self, session)
        ConfigListScreen.__init__(self, [], session=session)

        self["actions"] = ActionMap(["SetupActions", "OkCancelActions", "ColorActions"],
                                    {
            "cancel": self.keyCancel,
            "ok": self.keyOk,
            "green": self.keySave,
            "red": self.keyCancel,
            "yellow": self.keyYellow,
            "blue": self.resetDefaults,
        }, -2)

        self["key_green"] = Label(_("Save"))
        self["key_red"] = Label(_("Cancel"))
        self["key_blue"] = Label(_("Reset Defaults"))
        self["key_yellow"] = Label("")
        self["key_yellow_circle"] = Label("")
        self["key_yellow_shadow"] = Label("")
        self["help_text"] = Label("")

        self["lbl_menu"] = Label("MENU")
        self["lbl_info"] = Label("INFO")
        self["lbl_menu_circle"] = Label("")
        self["lbl_menu_shadow"] = Label("")
        self["lbl_info_circle"] = Label("")
        self["lbl_info_shadow"] = Label("")

        self._yellow_key_visible = False
        self._yellow_key_text = ""
        self._menu_key_visible = False
        self._info_key_visible = False
        self._menu_key_text = ""
        self._info_key_text = ""
        self._custom_help_text = None
        self.title = title
        self.onLayoutFinish.append(self.setWindowTitle)
        self.onLayoutFinish.append(self.buildMenu)
        self.onLayoutFinish.append(self._applyYellowKeyState)
        self.onLayoutFinish.append(self._applyMenuInfoKeyState)
        self.onLayoutFinish.append(self._updateHelpText)

    def _setWidgetVisible(self, widget_name, visible):
        try:
            widget = self[widget_name]
            if visible:
                widget.show()
            else:
                widget.hide()
        except Exception:
            pass

    def _applyYellowKeyState(self):
        try:
            self["key_yellow"].setText(
                self._yellow_key_text if self._yellow_key_visible else "")
        except Exception:
            pass
        for widget_name in ("key_yellow", "key_yellow_circle", "key_yellow_shadow"):
            self._setWidgetVisible(widget_name, self._yellow_key_visible)
        self._updateHelpText()

    def _applyMenuInfoKeyState(self):
        try:
            self["lbl_menu"].setText("MENU")
        except Exception:
            pass
        try:
            self["lbl_info"].setText("INFO")
        except Exception:
            pass
        for widget_name in ("lbl_menu", "lbl_menu_circle", "lbl_menu_shadow"):
            self._setWidgetVisible(widget_name, self._menu_key_visible)
        for widget_name in ("lbl_info", "lbl_info_circle", "lbl_info_shadow"):
            self._setWidgetVisible(widget_name, self._info_key_visible)
        self._updateHelpText()

    def _makeHelpText(self):
        if self._custom_help_text is not None:
            return self._custom_help_text
        help_parts = [
            _("Red: Cancel"),
            _("Green: Save"),
            _("Blue: Reset Defaults")
        ]
        if self._yellow_key_visible and self._yellow_key_text:
            help_parts.append(_("Yellow: %s") % self._yellow_key_text)
        if self._menu_key_visible and self._menu_key_text:
            help_parts.append(_("MENU: %s") % self._menu_key_text)
        if self._info_key_visible and self._info_key_text:
            help_parts.append(_("INFO: %s") % self._info_key_text)
        return "  |  ".join(help_parts)

    def _updateHelpText(self):
        try:
            self["help_text"].setText(self._makeHelpText())
        except Exception:
            pass

    def setHelpText(self, text):
        self._custom_help_text = text
        self._updateHelpText()

    def showYellowKey(self, text):
        self._yellow_key_visible = True
        self._yellow_key_text = text
        self._applyYellowKeyState()

    def hideYellowKey(self):
        self._yellow_key_visible = False
        self._yellow_key_text = ""
        self._applyYellowKeyState()

    def showMenuInfoKeys(self, menu_text="", info_text=""):
        self._menu_key_visible = bool(menu_text)
        self._info_key_visible = bool(info_text)
        self._menu_key_text = menu_text
        self._info_key_text = info_text
        self._applyMenuInfoKeyState()

    def hideMenuInfoKeys(self):
        self._menu_key_visible = False
        self._info_key_visible = False
        self._menu_key_text = ""
        self._info_key_text = ""
        self._applyMenuInfoKeyState()

    def keyYellow(self):
        pass

    def setWindowTitle(self):
        self.setTitle(self.title)

    def buildMenu(self):
        pass

    def resetDefaults(self):
        for x in self["config"].list:
            x[1].value = x[1].default
        self.buildMenu()

    def keyOk(self):
        try:
            ConfigListScreen.keyOK(self)
        except Exception:
            pass

    def keySave(self):
        for x in self["config"].list:
            x[1].save()
        configfile.save()
        self.close(True)

    def keyCancel(self):
        for x in self["config"].list:
            x[1].cancel()
        self.close()

    def handleInputHelpers(self):
        """
        Safely intercept VTI's internal UI checks to prevent
        'NoneType' instance crashes when scrolling through settings.
        """
        try:
            if hasattr(ConfigListScreen, "handleInputHelpers"):
                ConfigListScreen.handleInputHelpers(self)
        except Exception:
            pass
