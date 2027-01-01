"""Check the issue forms, templates and config.yml that GitHub reads from .github/ISSUE_TEMPLATE.

GitHub hides a form it cannot read in every contact-os repository without its own, and says so nowhere else.

Usage: python3 scripts/check_templates.py [folder]   (default .github/ISSUE_TEMPLATE; exits 1 on any problem)
Tests: python3 -m unittest tests/test_check_templates.py
"""

import pathlib
import re
import sys

import yaml


class Loader(yaml.SafeLoader):
    """Safe YAML that also refuses a key written twice (PyYAML keeps the last one silently)."""


def _mapping(loader, node):
    seen = set()
    for key, _ in node.value:
        if key.value in seen:
            raise yaml.constructor.ConstructorError(None, None, f"key '{key.value}' is written twice", key.start_mark)
        seen.add(key.value)
    return yaml.SafeLoader.construct_mapping(loader, node, deep=True)


Loader.add_constructor("tag:yaml.org,2002:map", _mapping)

TOP = {"title", "labels", "assignees", "projects", "type"}
# The attributes each body element may have; 'label' is required on all but markdown.
ATTRIBUTES = {
    "markdown": {"value"},
    "input": {"label", "description", "placeholder", "value"},
    "textarea": {"label", "description", "placeholder", "value", "render"},
    "dropdown": {"label", "description", "multiple", "options", "default"},
    "checkboxes": {"label", "description", "options"},
    "upload": {"label", "description"},
}


def text(value):
    return isinstance(value, str) and value.strip() != ""


def check_keys(errors, where, data, required, optional):
    for key in required:
        if not text(data.get(key)):
            errors.append(f"{where}: '{key}' must be non-empty text")
    for key in data:
        if key not in required and key not in optional:
            errors.append(f"{where}: unknown key '{key}'")


# The issue types contact-os has (gh api orgs/contact-os/issue-types). GitHub gives an issue from a template with any
# other type no type at all, so it drops out of the Initiative > Epic > Feature hierarchy. Add a type here when the
# organisation adds one.
ISSUE_TYPES = ("Task", "Bug", "Feature", "Initiative", "Epic")


def check_common(errors, where, data):
    kind = data.get("type")
    if isinstance(kind, str) and kind not in ISSUE_TYPES:
        errors.append(f"{where}: type '{kind}' is not an issue type of contact-os ({', '.join(ISSUE_TYPES)})")
    for key in ("title", "type"):
        if key in data and not isinstance(data[key], str):
            errors.append(f"{where}: '{key}' must be text")
    for key in ("labels", "assignees", "projects"):
        value = data.get(key, "")
        if not (isinstance(value, str) or isinstance(value, list) and all(map(text, value))):
            errors.append(f"{where}: '{key}' must be a list of text")


def check_form(errors, where, form):
    check_keys(errors, where, form, ("name", "description"), TOP | {"body"})
    check_common(errors, where, form)
    body = form.get("body")
    if not isinstance(body, list) or not body:
        errors.append(f"{where}: 'body' must be a list with at least one element")
        return
    ids, labels, fields = set(), set(), 0
    for number, item in enumerate(body, 1):
        at = f"{where}: body element {number}"
        if not isinstance(item, dict):
            errors.append(f"{at} must be a mapping")
            continue
        kind = item.get("type")
        if not isinstance(kind, str) or kind not in ATTRIBUTES:
            errors.append(f"{at}: type '{kind}' is not one of {', '.join(ATTRIBUTES)}")
            continue
        for key in sorted(item.keys() - {"type", "id", "attributes", "validations"}):
            errors.append(f"{at}: unknown key '{key}'")
        attributes = item.get("attributes")
        if not isinstance(attributes, dict):
            errors.append(f"{at}: 'attributes' must be a mapping")
            continue
        for key in sorted(attributes.keys() - ATTRIBUTES[kind]):
            errors.append(f"{at}: a {kind} has no attribute '{key}'")
        for key in ("description", "placeholder", "value", "render"):
            if key in attributes and not isinstance(attributes[key], str):
                errors.append(f"{at}: '{key}' must be text")
        if kind == "markdown":
            if not text(attributes.get("value")):
                errors.append(f"{at}: 'value' must be non-empty text")
            continue
        fields += 1
        label = attributes.get("label")
        if not text(label):
            errors.append(f"{at}: 'label' must be non-empty text")
        elif label in labels:
            errors.append(f"{at}: label '{label}' is used twice")
        else:
            labels.add(label)
        if "id" in item:
            name = item["id"]
            if not isinstance(name, str) or not re.fullmatch(r"[A-Za-z0-9_-]+", name):
                errors.append(f"{at}: id '{name}' may hold only letters, digits, - and _")
            elif name in ids:
                errors.append(f"{at}: id '{name}' is used twice")
            else:
                ids.add(name)
        validations = item.get("validations", {})
        if not isinstance(validations, dict):
            errors.append(f"{at}: 'validations' must be a mapping")
        elif not isinstance(validations.get("required", False), bool):
            errors.append(f"{at}: 'required' must be true or false")
        if kind in ("dropdown", "checkboxes"):
            options = attributes.get("options")
            if not isinstance(options, list) or not options:
                errors.append(f"{at}: 'options' must be a list with at least one option")
                continue
            if kind == "checkboxes":
                options = [o.get("label") if isinstance(o, dict) else None for o in options]
            if not all(map(text, options)):
                errors.append(f"{at}: every option needs text (quote yes, no, true and numbers)")
            elif len(set(options)) != len(options):
                errors.append(f"{at}: an option is listed twice")
            if "default" in attributes:
                # GitHub wants the position of an option, counted from 0, and hides the form otherwise.
                default = attributes["default"]
                if type(default) is not int or not 0 <= default < len(options):
                    errors.append(f"{at}: 'default' must be a whole number from 0 to {len(options) - 1}, the position of an option counted from 0, not {default!r}")
    if not fields:
        errors.append(f"{where}: 'body' needs at least one element that is not markdown")


def check_config(errors, where, config):
    for key in sorted(config.keys() - {"blank_issues_enabled", "contact_links"}):
        errors.append(f"{where}: unknown key '{key}'")
    if not isinstance(config.get("blank_issues_enabled", True), bool):
        errors.append(f"{where}: 'blank_issues_enabled' must be true or false")
    links = config.get("contact_links", [])
    if not isinstance(links, list):
        errors.append(f"{where}: 'contact_links' must be a list")
        return
    for number, link in enumerate(links, 1):
        if isinstance(link, dict):
            check_keys(errors, f"{where}: contact link {number}", link, ("name", "url", "about"), ())
        else:
            errors.append(f"{where}: contact link {number} must be a mapping")


def check_template(errors, where, front):
    check_keys(errors, where, front, ("name", "about"), TOP)
    check_common(errors, where, front)


def check_folder(folder=".github/ISSUE_TEMPLATE"):
    """Return (the template files found, the problems found in them)."""
    folder = pathlib.Path(folder)
    errors = []
    files = [p for p in sorted(folder.glob("*")) if p.suffix in (".md", ".yml", ".yaml")]
    if not files:
        errors.append(f"{folder}: no templates found")
    for path in files:
        source, check = path.read_text(encoding="utf-8"), check_form
        if path.suffix == ".md":
            front = re.match(r"---\n(.*?)\n---\n", source, re.S)
            if not front:
                errors.append(f"{path}: no front matter between two --- lines at the top")
                continue
            source, check = front[1], check_template
        elif path.stem == "config":
            check = check_config
        try:
            data = yaml.load(source, Loader)
        except yaml.YAMLError as error:
            errors.append(f"{path}: not valid YAML: {' '.join(str(error).split())}")
            continue
        if isinstance(data, dict):
            check(errors, str(path), data)
        else:
            errors.append(f"{path}: must be a mapping of keys to values")
    return files, errors


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    files, errors = check_folder(*argv[:1])
    for error in errors:
        print(f"::error::{error}")
    print(f"{len(files)} templates checked, {len(errors)} problems")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
