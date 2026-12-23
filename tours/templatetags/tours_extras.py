from django import template
from django.contrib.humanize.templatetags.humanize import intcomma

from tours.context_processors import whatsapp_url

register = template.Library()


@register.simple_tag
def wa_link(message=""):
    return whatsapp_url(message)


@register.filter
def hub_url(category):
    """Address of a trip family's hub page (/kilimanjaro-climbing/), or its automatic page until the hub exists."""
    from tours.models import Page
    from tours.redirects import CATEGORY_HUBS
    hub = CATEGORY_HUBS.get(category, category)
    if Page.objects.filter(slug=hub, is_active=True).exists():
        return f"/{hub}/"
    return f"/{category}/"


@register.filter
def usd(value):
    if value in (None, ""):
        return ""
    return f"${intcomma(int(value))}"


_INLINE = [
    (r"\*\*(.+?)\*\*", r"<strong>\1</strong>"),
    (r"\[([^\]]+)\]\(((?:https?://|/|mailto:|tel:)[^)\s]+)\)", r'<a href="\2">\1</a>'),
]


@register.filter
def md(text):
    """Tiny, safe Markdown for admin text: ## / ### headings, - lists, 1. lists, **bold**, [link](url), paragraphs.
    {email} becomes a link to CONTACT_EMAIL, so legal pages always show the same address as the footer."""
    import re
    from django.conf import settings
    from django.utils.html import escape
    from django.utils.safestring import mark_safe

    def inline(t):
        t = escape(t)
        for a, b in _INLINE:
            t = re.sub(a, b, t)
        return t

    out, para, items, kind = [], [], [], None

    def flush():
        nonlocal para, items, kind
        if para:
            out.append("<p>" + inline(" ".join(para)) + "</p>"); para = []
        if items:
            out.append(f"<{kind}>" + "".join(f"<li>{inline(i)}</li>" for i in items) + f"</{kind}>"); items = []; kind = None

    text = (text or "").replace("{email}", f"[{settings.CONTACT_EMAIL}](mailto:{settings.CONTACT_EMAIL})")
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            flush(); continue
        m = re.match(r"^(#{2,4})\s+(.*)", line)
        if m:
            flush(); level = len(m.group(1)); out.append(f"<h{level}>{inline(m.group(2))}</h{level}>"); continue
        m = re.match(r"^(?:[-*]|(\d+)[.)])\s+(.*)", line)
        if m:
            new = "ol" if m.group(1) else "ul"
            if para or (kind and kind != new):
                flush()
            kind = new; items.append(m.group(2)); continue
        if items:
            flush()
        para.append(line)
    flush()
    return mark_safe("\n".join(out))


@register.filter
def split(value, sep=","):
    return [v.strip() for v in str(value).split(sep) if v.strip()]
