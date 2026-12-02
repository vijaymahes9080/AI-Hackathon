from click.formatting import HelpFormatter

def test_structured_sections_capture():
    fmt = HelpFormatter()
    with fmt.section('Options'):
        fmt.write_dl([('--verbose', 'Enable verbose output')])
    sections = fmt.get_structured_sections()
    assert len(sections) == 1
    assert sections[0]['heading'] == 'Options'
    assert sections[0]['items'][0]['term'] == '--verbose'
