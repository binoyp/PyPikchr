"""Low-level bindings for the pikchr C library."""



class RenderResult:
    """Result of rendering a pikchr source to SVG."""

    @property
    def svg(self) -> str:
        """Rendered SVG markup."""

    @property
    def width(self) -> int:
        """SVG width in pixels."""

    @property
    def height(self) -> int:
        """SVG height in pixels."""

    @property
    def dark_mode(self) -> bool:
        """Whether dark-mode color inversion was applied."""

    @property
    def css_class(self) -> str | None:
        """CSS class applied to the <svg> element, if any."""

    def __str__(self) -> str: ...

    def __len__(self) -> int: ...

    def __repr__(self) -> str: ...

def render(source: str, css_class: str | None = None, dark_mode: bool = False) -> RenderResult:
    """
    Render pikchr source text to SVG.

    Raises PikchrError on parse or render failure.
    """

def version() -> str:
    """Return the underlying pikchr library version string."""
