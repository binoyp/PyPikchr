// nanobind wrapper around the pikchr C library.
//
// The C API is tiny:
//   char *pikchr(text, css_class, flags, &width, &height);
//   const char *pikchr_version(void);
// On error, pikchr() returns an HTML- or plaintext-encoded error message and
// stores a negative number in *pnWidth. We turn that into a Python exception.

#include <nanobind/nanobind.h>
#include <nanobind/stl/string.h>
#include <nanobind/stl/string_view.h>
#include <nanobind/stl/optional.h>

#include <cstdlib>
#include <optional>
#include <string>
#include <string_view>

extern "C" {
#include "pikchr.h"
}

namespace nb = nanobind;

namespace {

// RAII wrapper for buffers returned by pikchr() (malloc-allocated).
struct MallocBuffer {
    char* p = nullptr;
    explicit MallocBuffer(char* ptr) noexcept : p(ptr) {}
    ~MallocBuffer() { std::free(p); }
    MallocBuffer(const MallocBuffer&) = delete;
    MallocBuffer& operator=(const MallocBuffer&) = delete;
    MallocBuffer(MallocBuffer&& o) noexcept : p(o.p) { o.p = nullptr; }
};

struct RenderResult {
    std::string svg;
    int width = 0;
    int height = 0;
    bool dark_mode = false;
    std::optional<std::string> css_class;
};

// Custom Python exception type carrying both error renderings. Held as a
// raw, immortal PyObject* to avoid destructor-at-shutdown ordering issues.
PyObject* g_pikchr_error_type = nullptr;

[[noreturn]] void raise_pikchr_error(std::string plaintext, std::string html) {
    nb::object exc = nb::steal(PyObject_CallFunction(
        g_pikchr_error_type, "s", plaintext.c_str()));
    if (!exc) throw nb::python_error();
    nb::setattr(exc, "message", nb::cast(plaintext));
    nb::setattr(exc, "html_message", nb::cast(html));
    PyErr_SetObject(g_pikchr_error_type, exc.ptr());
    throw nb::python_error();
}

RenderResult render(std::string_view source,
                    std::optional<std::string> css_class,
                    bool dark_mode) {
    const char* class_arg = css_class ? css_class->c_str() : nullptr;
    unsigned int flags = 0;
    if (dark_mode) flags |= PIKCHR_DARK_MODE;

    int width = 0, height = 0;
    char* out = nullptr;
    {
        nb::gil_scoped_release release;
        out = pikchr(source.data(), class_arg, flags, &width, &height);
    }
    MallocBuffer guard(out);

    if (out == nullptr) {
        raise_pikchr_error("pikchr() returned NULL (out of memory?)", "");
    }

    if (width < 0) {
        // out holds an HTML-encoded error. Re-render with the plaintext flag
        // so the Python exception message is human-readable.
        std::string html_err(out);
        int w2 = 0, h2 = 0;
        char* plain = nullptr;
        {
            nb::gil_scoped_release release;
            plain = pikchr(source.data(), class_arg,
                           flags | PIKCHR_PLAINTEXT_ERRORS, &w2, &h2);
        }
        MallocBuffer plain_guard(plain);
        std::string plain_err = plain ? std::string(plain)
                                      : std::string("pikchr error (no detail)");
        raise_pikchr_error(std::move(plain_err), std::move(html_err));
    }

    RenderResult r;
    r.svg.assign(out);
    r.width = width;
    r.height = height;
    r.dark_mode = dark_mode;
    r.css_class = std::move(css_class);
    return r;
}

std::string version() {
    const char* v = pikchr_version();
    return v ? std::string(v) : std::string();
}

} // namespace

NB_MODULE(_pikchr_ext, m) {
    m.doc() = "Low-level bindings for the pikchr C library.";

    nb::class_<RenderResult>(m, "RenderResult",
        "Result of rendering a pikchr source to SVG.")
        .def_ro("svg", &RenderResult::svg, "Rendered SVG markup.")
        .def_ro("width", &RenderResult::width, "SVG width in pixels.")
        .def_ro("height", &RenderResult::height, "SVG height in pixels.")
        .def_ro("dark_mode", &RenderResult::dark_mode,
                "Whether dark-mode color inversion was applied.")
        .def_ro("css_class", &RenderResult::css_class,
                "CSS class applied to the <svg> element, if any.")
        .def("__str__", [](const RenderResult& r) { return r.svg; })
        .def("__len__", [](const RenderResult& r) { return r.svg.size(); })
        .def("__repr__", [](const RenderResult& r) {
            return "RenderResult(width=" + std::to_string(r.width) +
                   ", height=" + std::to_string(r.height) +
                   ", svg=<" + std::to_string(r.svg.size()) + " bytes>)";
        });

    g_pikchr_error_type = PyErr_NewExceptionWithDoc(
        "pypikchr._pikchr_ext.PikchrError",
        "Raised when pikchr fails to parse or render its input.\n\n"
        "Attributes:\n"
        "  message       — plaintext error description\n"
        "  html_message  — HTML-encoded error rendering",
        PyExc_ValueError, nullptr);
    if (!g_pikchr_error_type) throw nb::python_error();
    // Add to the module; the module owns a reference for its lifetime.
    m.attr("PikchrError") = nb::borrow(g_pikchr_error_type);

    m.def("render", &render,
          nb::arg("source"),
          nb::arg("css_class") = nb::none(),
          nb::arg("dark_mode") = false,
          "Render pikchr source text to SVG.\n\n"
          "Raises PikchrError on parse or render failure.");

    m.def("version", &version,
          "Return the underlying pikchr library version string.");
}
