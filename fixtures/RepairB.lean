prelude
import Init.Prelude
namespace RepairB
theorem named {p q : Prop} (h : q) : Or p q := Or.inr h
theorem forward {p q : Prop} (h : And p q) : p := And.left h
theorem nonmatching {p q : Prop} (h : And p q) : q := And.right h
theorem apply {p q : Prop} (f : p → q) (h : p) : q := f h
end RepairB
