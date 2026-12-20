from services.theme import (
    apply_theme,
    render_disclaimer,
    render_footer,
    render_header,
)


def setup_page(title, subtitle):
    apply_theme(
        title + " | ICU-AMR Sentinel"
    )

    render_header(
        title,
        subtitle,
    )


def finish_page(disclaimer=None):
    render_disclaimer(
        disclaimer
    )

    render_footer()