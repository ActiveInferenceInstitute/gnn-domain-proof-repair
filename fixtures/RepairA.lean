prelude
import Init.Prelude
namespace RepairA
theorem named {p q : Prop} (h : p) : Or p q := Or.inl h
theorem forward {p : Prop} (h : p) : p := h
theorem nonmatching {q : Prop} (h : q) : And q q := And.intro h h
theorem pair {p q : Prop} (hp : p) (hq : q) : And p q := And.intro hp hq
end RepairA
