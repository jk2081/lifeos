from frappe.model.document import Document


class LifeNoteSource(Document):
	def get_invalid_links(self, is_submittable=False):
		"""A chat the page was made in may be deleted later (issue 162): the source stays, so a missing chat is not checked as a link (Frappe would
		blank the name). The page's own check says the chat is in its space while it exists."""
		if self.source_doctype == "Life Ask Thread":
			return [], []
		return super().get_invalid_links(is_submittable)
