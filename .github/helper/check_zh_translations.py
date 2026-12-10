import subprocess
import sys
from gettext import GNUTranslations
from io import BytesIO
from itertools import count
from pathlib import Path
from string import Formatter

from babel.messages.mofile import write_mo
from babel.messages.pofile import read_po

PO_PATH = Path("frappe/locale/zh.po")


def brace_fields(text):
	indexes = count()
	return {field or str(next(indexes)) for _, field, _, _ in Formatter().parse(text) if field is not None}


def check_catalog(base_sha):
	base = subprocess.check_output(["git", "show", f"{base_sha}:{PO_PATH.as_posix()}"])
	previous = read_po(BytesIO(base), abort_invalid=True)
	with PO_PATH.open("rb") as file:
		catalog = read_po(file, abort_invalid=True)

	binary = BytesIO()
	write_mo(binary, catalog)
	binary.seek(0)
	compiled = GNUTranslations(binary)

	checked = 0
	errors = []
	for message in catalog:
		if not message.id or not message.string or message.fuzzy:
			continue
		old = previous.get(message.id, message.context)
		if old and old.id == message.id and old.string == message.string and old.flags == message.flags:
			continue

		checked += 1
		label = f"{message.id!r} (context: {message.context!r})"
		problems = [str(error) for error in message.check(catalog)]
		sources = (message.id,) if isinstance(message.id, str) else message.id
		translations = (message.string,) if isinstance(message.string, str) else message.string
		if "python-brace-format" in message.flags:
			try:
				for index, translation in enumerate(translations):
					source = sources[min(index, len(sources) - 1)]
					if translation and brace_fields(source) != brace_fields(translation):
						problems.append("brace placeholders differ from the source")
			except ValueError as error:
				problems.append(str(error))

		if message.pluralizable:
			if message.context is None:
				results = tuple(compiled.ngettext(*sources, n) for n in (1, 2))
			else:
				results = tuple(compiled.npgettext(message.context, *sources, n) for n in (1, 2))
			expected = (translations[0],) * 2
		elif message.context is None:
			results = (compiled.gettext(message.id),)
			expected = translations
		else:
			results = (compiled.pgettext(message.context, message.id),)
			expected = translations
		if results != expected:
			problems.append("translation is missing or changed in the compiled catalog")
		errors.extend(f"{label}: {problem}" for problem in problems)

	if errors:
		raise SystemExit("\n".join(errors))
	print(f"Validated {checked} changed Simplified Chinese translations and compiled the catalog.")


if __name__ == "__main__":
	check_catalog(sys.argv[1])
