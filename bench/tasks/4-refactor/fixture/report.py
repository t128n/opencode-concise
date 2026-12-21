def csv_report(rows, columns):
    lines = []
    header = []
    for col in columns:
        text = str(col)
        if "," in text or '"' in text or "\n" in text:
            text = '"' + text.replace('"', '""') + '"'
        header.append(text)
    lines.append(",".join(header))
    for row in rows:
        fields = []
        for col in columns:
            value = row.get(col)
            text = "" if value is None else str(value)
            if "," in text or '"' in text or "\n" in text:
                text = '"' + text.replace('"', '""') + '"'
            fields.append(text)
        lines.append(",".join(fields))
    return "\n".join(lines)


def tsv_report(rows, columns):
    lines = []
    header = []
    for col in columns:
        text = str(col)
        text = text.replace("\t", " ").replace("\n", " ")
        header.append(text)
    lines.append("\t".join(header))
    for row in rows:
        fields = []
        for col in columns:
            value = row.get(col)
            text = "" if value is None else str(value)
            text = text.replace("\t", " ").replace("\n", " ")
            fields.append(text)
        lines.append("\t".join(fields))
    return "\n".join(lines)
