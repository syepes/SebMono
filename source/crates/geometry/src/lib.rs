//! Evaluate coordinates in font units. Component matrices stay dimensionless.
use pyo3::exceptions::PyValueError;
use pyo3::prelude::*;

#[pyfunction]
fn blend(a: Vec<f64>, b: Vec<f64>, t: f64) -> PyResult<Vec<f64>> {
    if a.len() != b.len() || !(0.0..=1.0).contains(&t) {
        return Err(PyValueError::new_err("incompatible master coordinates"));
    }
    Ok(a.iter().zip(b).map(|(x, y)| x + (y - x) * t).collect())
}

fn deform(points: &mut [f64], transform: [f64; 6], component: bool) -> bool {
    let [center, scale_x, scale_y, shear, dx, dy] = transform;
    let stride = if component { 6 } else { 2 };
    if !points.len().is_multiple_of(stride) || !transform.iter().all(|v| v.is_finite()) {
        return false;
    }
    for item in points.chunks_exact_mut(stride) {
        let x = item[stride - 2];
        let y = item[stride - 1];
        item[stride - 2] = (center + (x - center) * scale_x + y * shear + dx).round();
        item[stride - 1] = (y * scale_y + dy).round();
    }
    points.iter().all(|v| v.is_finite() && v.abs() < 32768.)
}

#[pyfunction]
fn transform(mut points: Vec<f64>, matrix: [f64; 6], component: bool) -> PyResult<Vec<f64>> {
    if !deform(&mut points, matrix, component) {
        return Err(PyValueError::new_err("invalid geometry"));
    }
    Ok(points)
}

#[pymodule]
fn sebmono_geometry(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_function(wrap_pyfunction!(blend, m)?)?;
    m.add_function(wrap_pyfunction!(transform, m)?)?;
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn translation_preserves_matrix() {
        let mut c = [1., 0., 0., 1., 45., 25.];
        assert!(deform(&mut c, [0., 1., 1., 0., 10., -5.], true));
        assert_eq!(c, [1., 0., 0., 1., 55., 20.]);
        assert!(!deform(&mut c, [f64::NAN; 6], false));
    }
}
