import logging

from common.parsing.parser import IParser
from common.parsing.xml_extractors import (
    AttributeExtractor,
    CustomExtractor,
    TextExtractor,
)
from common.utils import extract_text

logger = logging.getLogger("airflow.task")


class ElsevierParser(IParser):
    def __init__(self):
        self.dois = None
        self.year = None
        self.article_type_mapping = {
            "article": "article",
            "sco": "article",
            "fla": "article",
            "abs": "article",
            "rev": "article",
            "add": "addendum",
            "edb": "editorial",
            "edi": "editorial",
            "err": "erratum",
            "ret": "retraction",
            "rem": "retraction",
            "adv": "other",
            "ann": "other",
            "brv": "other",
            "cal": "other",
            "chp": "other",
            "cnf": "other",
            "con": "other",
            "cop": "other",
            "cor": "other",
            "crp": "other",
            "dis": "other",
            "dup": "other",
            "exm": "other",
            "ind": "other",
            "lit": "other",
            "mis": "other",
            "nws": "other",
            "ocn": "other",
            "pgl": "other",
            "pnt": "other",
            "prp": "other",
            "prv": "other",
            "pub": "other",
            "req": "other",
            "ssu": "other",
        }
        extractors = [
            CustomExtractor(
                destination="dois",
                extraction_function=self._get_dois,
                required=True,
            ),
            TextExtractor(
                destination="abstract",
                source=[
                    "head/abstract/abstract-sec/simple-para",
                    "simple-head/abstract/abstract-sec/simple-para",
                ],
                all_content_between_tags=True,
                required=False,
            ),
            TextExtractor(
                destination="title",
                source=["head/title", "simple-head/title"],
                all_content_between_tags=True,
            ),
            TextExtractor(
                destination="subtitle",
                source=["head/subtitle", "simple-head/subtitle"],
                all_content_between_tags=True,
                required=False,
            ),
            CustomExtractor(
                destination="authors",
                extraction_function=self._get_authors,
                required=True,
            ),
            TextExtractor(
                destination="collaboration",
                source="author-group/collaboration/text/",
                required=False,
            ),
            TextExtractor(
                destination="copyright_holder",
                source="item-info/copyright",
                required=False,
            ),
            AttributeExtractor(
                destination="copyright_year",
                source="item-info/copyright",
                attribute="year",
            ),
            TextExtractor(
                destination="copyright_statement",
                source="item-info/copyright",
                required=False,
            ),
            CustomExtractor(
                destination="journal_doctype",
                extraction_function=self._get_journal_doctype,
            ),
            CustomExtractor(
                destination="data_availability",
                extraction_function=self._get_data_availability,
            ),
        ]
        super().__init__(extractors)

    def _get_dois(self, article):
        node = article.find("item-info/doi")
        if node is None:
            return
        dois = node.text
        if dois:
            logger.info("Parsing dois for article. Dois: %s", dois)
            self.dois = dois
            return [dois]
        return

    def _get_authors(self, article):
        """Get the authors."""
        authors = []

        author_groups = article.findall("head/author-group")
        if not author_groups:
            author_groups = article.findall("simple-head/author-group")

        author_collab_groups = article.findall(
            "head/author-group/collaboration/author-group"
        )
        if not author_collab_groups:
            author_collab_groups = article.findall(
                "simple-head/author-group/collaboration/author-group"
            )

        for author_group in author_groups + author_collab_groups:
            if author_group is not None:
                authors += self._get_authors_details(author_group)

        return authors

    def _get_authors_details(self, author_group):
        authors = []
        for author in author_group.findall("author"):
            orcid = author.get("orcid")
            surname = extract_text(
                article=author, path="surname", field_name="surname", dois=self.dois
            )
            given_names = extract_text(
                article=author,
                path="given-name",
                field_name="given-name",
                dois=self.dois,
            )
            emails = extract_text(
                article=author, path="e-address", field_name="email", dois=self.dois
            )
            ref_ids = [cross.get("refid") for cross in author.findall("cross-ref")]
            affiliations = self._get_affiliations(
                ref_ids, author_group, author_name=f"{given_names} {surname}"
            )

            auth_dict = {}
            if surname:
                auth_dict["surname"] = surname
            if given_names:
                auth_dict["given_names"] = given_names
            if affiliations:
                auth_dict["affiliations"] = affiliations
            if emails:
                auth_dict["email"] = emails
            if orcid:
                auth_dict["orcid"] = orcid
            authors.append(auth_dict)

        if not authors:
            logger.error("No authors found for article. Article: %s", self.dois)
        return authors

    def _get_affiliations(self, ref_ids, author_group, author_name=""):
        affiliations = []
        for ref_id in ref_ids:
            self._get_affiliation(
                article=author_group, ref_id=ref_id, affiliations=affiliations
            )
        if affiliations:
            return affiliations

        # Per-institution author groups list their one affiliation without
        # cross-refs, so it belongs to every author in the group. With more
        # than one we can't tell which applies, and attaching all of them
        # credits the author to every institution in the collaboration.
        group_affiliations = author_group.findall("affiliation")
        if len(group_affiliations) != 1:
            if group_affiliations:
                logger.warning(
                    "Could not resolve affiliations for author %s (refs: %s) "
                    "among %d group affiliations. DOIs: %s",
                    author_name,
                    ref_ids,
                    len(group_affiliations),
                    self.dois,
                )
            return affiliations
        self._get_affiliation(article=group_affiliations[0], affiliations=affiliations)
        return affiliations

    def _get_affiliation(self, article, ref_id="", affiliations=None):
        if affiliations is None:
            affiliations = []
        ref_id_value = f"affiliation/[@id='{ref_id}']/" if ref_id else ""
        affiliation_value = extract_text(
            article=article,
            path=f"{ref_id_value}textfn",
            field_name="affiliation_value",
            dois=self.dois,
        )
        organization = extract_text(
            article=article,
            path=f"{ref_id_value}affiliation/organization",
            field_name="organization",
            dois=self.dois,
        )
        country = extract_text(
            article=article,
            path=f"{ref_id_value}affiliation/country",
            field_name="country",
            dois=self.dois,
        )

        if affiliation_value:
            affiliation = {"value": affiliation_value}

            if organization is not None:
                affiliation["organization"] = organization
            if country is not None:
                affiliation["country"] = country

            affiliations.append(affiliation)
        else:
            affiliation_value = extract_text(
                article=article,
                path=f"{ref_id_value}affiliation/address-line",
                field_name="affiliation_value",
                dois=self.dois,
            )
            if affiliation_value:
                affiliations.append(
                    {
                        "value": affiliation_value,
                    }
                )

    def _get_journal_doctype(self, article):
        node = article.find(".")
        value = node.get("docsubtype")
        if not value:
            logger.error("Article-type is not found in XML. Article: %s", self.dois)
            return None
        try:
            self.journal_doctype = self.article_type_mapping[value]
            return self.journal_doctype
        except KeyError:
            logger.error(
                "Unmapped article type %s for article %s",
                value,
                self.dois,
            )
        except Exception:
            logger.error("Unknown error for article %s", self.dois)

    def _get_data_availability(self, article):
        data_availability_node = article.find(".//data-availability")
        result = {"statement": None, "urls": None}

        if data_availability_node:
            statement_parts = []
            for para in data_availability_node.findall("para"):
                para_text = extract_text(
                    article=para,
                    path=".",
                    field_name="data_availability_statement",
                    dois=self.dois,
                )
                if para_text:
                    statement_parts.append(para_text)

            urls = []
            for inter_ref in data_availability_node.findall(".//inter-ref"):
                url = inter_ref.get("{http://www.w3.org/1999/xlink}href")
                if url:
                    urls.append(url)

            if statement_parts:
                result["statement"] = " ".join(statement_parts)
            if urls:
                result["urls"] = urls

        return result if result else None
