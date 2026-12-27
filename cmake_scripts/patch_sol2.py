#!/usr/bin/env python3
"""Patch sol2's optional<T&>::emplace to avoid missing this->construct().

sol2 v3.3.0's optional<T&> specialization does not inherit from
optional_operations_base, so this->construct() is not a member. Clang's
two-phase name lookup rejects it; GCC accepts it transitively. References just
rebind m_value, so replace the variadic emplace with a single-argument one
that rebinds m_value directly.
"""
import re
import sys

TAB = chr(9)
NL = chr(10)


def patch(path):
    content = open(path, encoding="utf-8").read()

    pattern = (
        "template <class... Args>" + NL + TAB + TAB +
        "T& emplace(Args&&... args) noexcept {" + NL +
        TAB + TAB + TAB +
        'static_assert(std::is_constructible<T, Args&&...>::value, "T must be constructible with Args");' + NL + NL +
        TAB + TAB + TAB + "*this = nullopt;" + NL +
        TAB + TAB + TAB + "this->construct(std::forward<Args>(args)...);" + NL +
        TAB + TAB + "}"
    )
    replacement = (
        "template <class U>" + NL + TAB + TAB +
        "T& emplace(U&& u) noexcept {" + NL +
        TAB + TAB + TAB +
        'static_assert(std::is_constructible<T, U&&>::value, "T must be constructible with U&&");' + NL + NL +
        TAB + TAB + TAB + "*this = nullopt;" + NL +
        TAB + TAB + TAB + "m_value = std::addressof(static_cast<T&>(u));" + NL +
        TAB + TAB + TAB + "return *m_value;" + NL +
        TAB + TAB + "}"
    )

    new, n = re.subn(re.escape(pattern), replacement, content)
    if n == 0:
        print("ERROR: sol2 optional<T&>::emplace pattern did not match", file=sys.stderr)
        return 1
    if n > 1:
        print("ERROR: sol2 pattern matched %d times (expected 1)" % n, file=sys.stderr)
        return 1
    open(path, "w", encoding="utf-8").write(new)
    print("Patched sol2 optional<T&>::emplace")
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("usage: patch_sol2.py <optional_implementation.hpp path>", file=sys.stderr)
        sys.exit(2)
    sys.exit(patch(sys.argv[1]))
