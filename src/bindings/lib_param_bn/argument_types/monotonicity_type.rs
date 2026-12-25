use crate::throw_type_error;
use biodivine_lib_param_bn::Monotonicity;
use pyo3::types::PyString;
use pyo3::{Borrowed, Bound, FromPyObject, IntoPyObject, PyAny, PyErr, Python};
use std::convert::Infallible;

/// A Python representation of `Monotonicity`: a regulation can be activating (`"+"`,
/// `"positive"`, `"activation"`), inhibiting (`"-"`, `"negative"`, `"inhibition"`), or dual,
/// i.e. non-monotonic (`"*"`, `"dual"`).
#[derive(Copy, Clone, Debug, PartialEq, Eq, Hash)]
pub struct MonotonicityType(Monotonicity);

impl MonotonicityType {
    pub fn monotonicity(self) -> Monotonicity {
        Monotonicity::from(self)
    }
}

impl<'a, 'py> FromPyObject<'a, 'py> for MonotonicityType {
    type Error = PyErr;

    fn extract(obj: Borrowed<'a, 'py, PyAny>) -> Result<Self, Self::Error> {
        // For backwards compatibility, we also accept `bool`, but this is not
        // officially part of the public API.
        if let Ok(v) = obj.extract::<bool>() {
            return match v {
                true => Ok(MonotonicityType(Monotonicity::Activation)),
                false => Ok(MonotonicityType(Monotonicity::Inhibition)),
            };
        }
        if let Ok(v) = obj.extract::<String>() {
            match v.as_str() {
                "positive" | "+" | "activation" => {
                    return Ok(MonotonicityType(Monotonicity::Activation));
                }
                "negative" | "-" | "inhibition" => {
                    return Ok(MonotonicityType(Monotonicity::Inhibition));
                }
                "dual" | "*" => return Ok(MonotonicityType(Monotonicity::Dual)),
                _ => (),
            }
        }

        throw_type_error(format!(
            "Expected one of `positive`/`negative`/`dual`/`+`/`-`/`*` (or deprecated `bool`). Got `{obj:?}`."
        ))
    }
}

impl<'py> IntoPyObject<'py> for MonotonicityType {
    type Target = PyString;
    type Output = Bound<'py, PyString>;
    type Error = Infallible;

    fn into_pyobject(self, py: Python<'py>) -> Result<Self::Output, Self::Error> {
        match self.0 {
            Monotonicity::Activation => "+",
            Monotonicity::Inhibition => "-",
            Monotonicity::Dual => "*",
        }
        .into_pyobject(py)
    }
}

impl From<MonotonicityType> for Monotonicity {
    fn from(value: MonotonicityType) -> Self {
        value.0
    }
}

impl From<Monotonicity> for MonotonicityType {
    fn from(value: Monotonicity) -> Self {
        MonotonicityType(value)
    }
}
