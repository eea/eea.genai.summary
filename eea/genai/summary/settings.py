"""Image AI settings; core only knows the generic settings-section contract."""

from zope.interface import implementer

from eea.genai.core.errors import AgentDisabled
from eea.genai.core.interfaces import IGenAISettingsSection
from eea.genai.core.settings import get_settings_value, is_enabled
from eea.genai.summary.interfaces import IImageAISettings


def is_image_ai_enabled():
    """Both master and Image-specific switches must allow generation."""
    return is_enabled() and bool(
        get_settings_value(IImageAISettings, "image_ai_enabled")
    )


def is_image_ai_allowed(content_type):
    """Return True when Image AI is allowed for the given content type.

    The default allows Image only; an explicitly empty list allows every type.
    """
    allowed = get_settings_value(IImageAISettings, "image_ai_allowed_content_types")
    return not allowed or content_type in allowed


def require_image_ai_enabled():
    """Reject direct generation calls as well as REST requests when disabled."""
    if not is_image_ai_enabled():
        raise AgentDisabled("Image AI features are disabled in the controlpanel")


def require_genai_enabled():
    """Reject summary generation when the GenAI master switch is off."""
    if not is_enabled():
        raise AgentDisabled("GenAI features are disabled in the controlpanel")


def is_summary_allowed(obj, properties=None):
    """False only when the behavior or the unsaved form opted out."""
    if isinstance(properties, dict) and "allow_llm_summary" in properties:
        return properties["allow_llm_summary"] is not False
    return getattr(obj, "allow_llm_summary", True) is not False


def get_image_ai_limits():
    """Return the shared title/alt and description character limits."""
    return (
        get_settings_value(IImageAISettings, "image_title_alt_max_length"),
        get_settings_value(IImageAISettings, "image_description_max_length"),
    )


@implementer(IGenAISettingsSection)
class ImageAISettingsSection:
    """ZCML-registered controlpanel fields and public Image feature flag."""

    schema = IImageAISettings

    def get_public_settings(self):
        return {
            "enabled": bool(get_settings_value(self.schema, "image_ai_enabled")),
            "allowed_content_types": list(
                get_settings_value(self.schema, "image_ai_allowed_content_types") or ()
            ),
        }
