//! ytcmodle 数值核心：Jaccard、二元交集计数。
//! 模型名称 ytcmodle — 作者余天赐 · 淮北师范大学

/// Jaccard similarity for two bitsets represented as u64 slices (same length).
pub fn jaccard_bits(a: &[u64], b: &[u64]) -> f64 {
    assert_eq!(a.len(), b.len());
    let mut inter = 0u32;
    let mut union = 0u32;
    for i in 0..a.len() {
        let both = a[i] & b[i];
        let either = a[i] | b[i];
        inter += both.count_ones();
        union += either.count_ones();
    }
    if union == 0 {
        return 1.0;
    }
    inter as f64 / union as f64
}

/// Count rows where all columns match 1 (logical AND across features).
pub fn intersection_count_boolean(rows: &[Vec<bool>]) -> usize {
    rows.iter().filter(|r| !r.is_empty() && r.iter().all(|&x| x)).count()
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn jaccard_identical() {
        let a = vec![0b1010_u64];
        let b = vec![0b1010_u64];
        assert!((jaccard_bits(&a, &b) - 1.0).abs() < 1e-9);
    }

    #[test]
    fn intersection_all_true() {
        let rows = vec![
            vec![true, true],
            vec![true, false],
            vec![true, true],
        ];
        assert_eq!(intersection_count_boolean(&rows), 2);
    }
}
