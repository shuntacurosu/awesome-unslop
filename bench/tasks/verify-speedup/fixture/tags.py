def merge_tags(*groups):
    """複数のタグの並びを、最初に出た順を保って 1 つにまとめる。重複は除く。"""
    merged = []
    for group in groups:
        for tag in group:
            if tag not in merged:
                merged.append(tag)
    return merged
