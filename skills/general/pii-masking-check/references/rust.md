# Rust

Let the type system prevent leaks. Wrap sensitive values in a type that cannot print its contents.

```rust
use std::fmt;

pub struct Sensitive<T>(T);

impl<T> Sensitive<T> {
    pub fn new(value: T) -> Self { Self(value) }
    /// Search for calls to this to review every use of the real value.
    pub fn expose(&self) -> &T { &self.0 }
}

impl<T> fmt::Debug for Sensitive<T> {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result { f.write_str("[REDACTED]") }
}

#[derive(Debug)]
pub struct Member {
    pub id: u64,
    pub ssn: Sensitive<String>,
}
```

- `#[derive(Debug)]` prints every field, so `{:?}` on a struct with plain strings leaks.
- Do not implement `Display` or `Serialize` for the wrapper. Code that tries to print or serialize it then fails to compile.
- The `secrecy` crate has similar wrappers that also clear memory, and suits passwords and keys.
- With `tracing`, `#[instrument]` records all function arguments. Use `#[instrument(skip_all, fields(member_id = member.id))]`.
- Error types often hold the input that failed. Check their `Display` text.

## Test

```rust
#[test]
fn debug_output_holds_no_personal_data() {
    let member = Member { id: 7, ssn: Sensitive::new("900-00-0001".to_string()) };
    assert!(!format!("{member:?}").contains("900-00-0001"));
}
```
