import xml.etree.ElementTree as ET
from io import BytesIO
from os import listdir, path

import pytest
from common.enhancer import Enhancer
from springer.parser import SpringerParser
from springer.springer_process_file import (
    extract_text_from_pdf,
    process_xml,
    springer_parse_pdf,
)


@pytest.fixture(scope="module")
def parser():
    return SpringerParser()


@pytest.fixture
def articles(datadir):
    articles = []
    for filename in sorted(listdir(datadir)):
        if filename.endswith(".xml"):
            with open(datadir / filename) as file:
                xml = process_xml(file.read())
                articles.append(ET.fromstring(xml))
    return articles


@pytest.fixture
def parsed_articles(parser, articles):
    return [parser._publisher_specific_parsing(article) for article in articles]


def test_equation_and_italic_removal():
    input_expected = [
        (
            """
            <ArticleTitle Language="En" OutputMedium="All">
                Measurement of the inclusive branching fractions for
                <InlineEquation ID="IEq1">
                    <EquationSource Format="TEX"><![CDATA[$${B}_{s}^{0}$$]]></EquationSource>
                </InlineEquation>
                decays into <Emphasis Type="Italic">D</Emphasis> mesons via hadronic tagging
            </ArticleTitle>
        """,
            """
            <ArticleTitle Language="En" OutputMedium="All"> Measurement of the inclusive branching fractions for $${B}_{s}^{0}$$ decays into $\\textit{D}$ mesons via hadronic tagging </ArticleTitle>
        """.replace("\n", "").strip(),
        ),
        (
            """
        <ArticleTitle Language="En" OutputMedium="All">
            Measurement of the inclusive branching fractions for
            <InlineEquation ID="IEq1">
                <EquationSource Format="TEX">$${B}_{s}^{0}$$</EquationSource>
            </InlineEquation>
            decays into <Emphasis Type="Italic">D</Emphasis> mesons via hadronic tagging
        </ArticleTitle>
        """,
            """
            <ArticleTitle Language="En" OutputMedium="All"> Measurement of the inclusive branching fractions for $${B}_{s}^{0}$$ decays into $\\textit{D}$ mesons via hadronic tagging </ArticleTitle>
        """.replace("\n", "").strip(),
        ),
    ]

    for input_str, expected in input_expected:
        result = process_xml(input_str)
        assert result == expected


def test_weird_titles(parsed_articles):
    parsed_titles = sorted([a.get("title") for a in parsed_articles])
    expected_results = sorted(
        [
            "$$(g-2)_{e,\\mu }$$ anomalies and decays $$h\\rightarrow e_a e_b$$ , $$Z\\rightarrow e_ae_b$$ , and $$e_b\\rightarrow e_a \\gamma $$ in a two Higgs doublet model with inverse seesaw neutrinos",
            "$$\\Lambda $$ polarization in very high energy heavy ion collisions as a probe of the quark–gluon plasma formation and properties",
            "A strategy for a general search for new phenomena using data-derived signal regions and its application within the ATLAS experiment",
            "Measurement of the inclusive branching fractions for $${B}_{s}^{0}$$ decays into $\\textit{D}$ mesons via hadronic tagging",
            "Quasi-normal modes of slowly-rotating Johannsen black holes",
            "Revisiting the mechanical properties of the nucleon",
            "Spin one matter fields",
            "Symmetry breaking in quantum curves and super Chern-Simons matrix models",
        ]
    )

    assert expected_results == parsed_titles


def test_authors(parsed_articles):
    expected_results = (
        [
            {
                "affiliations": [
                    {
                        "organization": "Kyoto University",
                        "value": "Center for Gravitational Physics, Yukawa Institute for Theoretical Physics, "
                        "Kyoto University, Sakyo-ku, Kyoto, 606-8502, Japan",
                        "country": "Japan",
                    }
                ],
                "surname": "Kubo",
                "given_names": "Naotaka",
                "email": "naotaka.kubo@yukawa.kyoto-u.ac.jp",
            },
            {
                "affiliations": [
                    {
                        "organization": "Osaka City University",
                        "value": "Department of Physics, Graduate School of Science, Osaka City University, Sumiyoshi-ku, "
                        "Osaka, 558-8585, Japan",
                        "country": "Japan",
                    },
                    {
                        "organization": "Nambu Yoichiro Institute of Theoretical and Experimental Physics (NITEP)",
                        "value": "Nambu Yoichiro Institute of Theoretical and Experimental Physics (NITEP), Sumiyoshi-ku, "
                        "Osaka, 558-8585, Japan",
                        "country": "Japan",
                    },
                    {
                        "organization": "Osaka City University Advanced Mathematical Institute (OCAMI)",
                        "value": "Osaka City University Advanced Mathematical Institute (OCAMI), "
                        "Sumiyoshi-ku, Osaka, 558-8585, Japan",
                        "country": "Japan",
                    },
                ],
                "orcid": "my-test-orcid",
                "surname": "Moriyama",
                "given_names": "Sanefumi",
                "email": "moriyama@sci.osaka-cu.ac.jp",
            },
            {
                "affiliations": [
                    {
                        "organization": "School of Physics, Korea Institute for Advanced Study",
                        "value": "School of Physics, Korea Institute for Advanced Study, Dongdaemun-gu, Seoul, 02455, Korea",
                        "country": "Korea",
                    }
                ],
                "surname": "Nosaka",
                "given_names": "Tomoki",
                "email": "nosaka@yukawa.kyoto-u.ac.jp",
            },
        ],
        [
            {
                "affiliations": [
                    {
                        "organization": "Université Paris-Saclay",
                        "value": "Centre de Physique Théorique, École polytechnique, CNRS, "
                        "Université Paris-Saclay, Palaiseau, 91128, France",
                        "country": "France",
                    }
                ],
                "surname": "Lorcé",
                "given_names": "Cédric",
            },
            {
                "affiliations": [
                    {
                        "organization": "Université Paris-Saclay",
                        "value": "IRFU, CEA, Université Paris-Saclay, Gif-sur-Yvette, 91191, France",
                        "country": "France",
                    }
                ],
                "surname": "Moutarde",
                "given_names": "Hervé",
            },
            {
                "affiliations": [
                    {
                        "organization": "Université Paris-Saclay",
                        "value": "Centre de Physique Théorique, École polytechnique, CNRS, "
                        "Université Paris-Saclay, Palaiseau, 91128, France",
                        "country": "France",
                    },
                    {
                        "organization": "Université Paris-Saclay",
                        "value": "IRFU, CEA, Université Paris-Saclay, Gif-sur-Yvette, 91191, France",
                        "country": "France",
                    },
                ],
                "surname": "Trawiński",
                "given_names": "Arkadiusz",
                "email": "Arkadiusz.Trawinski@cea.fr",
            },
        ],
    )

    for authors, parsed_article in zip(expected_results, parsed_articles, strict=False):
        assert authors == parsed_article["authors"]

        for author in authors:
            for aff in author.get("affiliations", []):
                if aff.get("country") == "Korea":
                    aff["country"] = "South Korea"

        assert Enhancer()("Springer", parsed_article)["authors"] == authors


def test_title(parsed_articles):
    titles = (
        "Symmetry breaking in quantum curves and super Chern-Simons matrix models",
        "Revisiting the mechanical properties of the nucleon",
        "A strategy for a general search for new phenomena using data-derived signal regions and its "
        "application within the ATLAS experiment",
    )
    for title, article in zip(titles, parsed_articles, strict=False):
        assert "title" in article
        assert article["title"] == title


def test_date_published(parsed_articles):
    dates_published = ("2019-01-28", "2019-01-29", "2019-02-06")
    for date_published, article in zip(dates_published, parsed_articles, strict=False):
        assert "date_published" in article
        assert article["date_published"] == date_published


def test_license(parsed_articles):
    expected_licenses = (
        [
            {
                "license": "CC-BY-3.0",
                "url": "https://creativecommons.org/licenses/by/3.0",
            }
        ],
        [
            {
                "license": "CC-BY-4.0",
                "url": "https://creativecommons.org/licenses/by/4.0",
            }
        ],
        [
            {
                "license": "CC-BY-4.0",
                "url": "https://creativecommons.org/licenses/by/4.0",
            }
        ],
    )
    for expected_license, article in zip(
        expected_licenses, parsed_articles, strict=False
    ):
        assert "license" in article
        assert article["license"] == expected_license


def test_dois(parsed_articles):
    dois = (
        "10.1007/JHEP01(2019)210",
        "10.1140/epjc/s10052-019-6572-3",
        "10.1140/epjc/s10052-019-6540-y",
    )
    for doi, article in zip(dois, parsed_articles, strict=False):
        assert "dois" in article
        assert article["dois"] == [doi]


def test_collections(parsed_articles):
    collections = (
        ["Journal of High Energy Physics"],
        ["European Physical Journal C"],
        ["European Physical Journal C"],
    )
    for collection, article in zip(collections, parsed_articles, strict=False):
        assert "collections" in article
        for coll in collection:
            assert coll in article["collections"]


def test_collaborations(parsed_articles):
    collaborations = ([], [], ["ATLAS Collaboration"])
    for collaboration, article in zip(collaborations, parsed_articles, strict=False):
        if collaboration:
            assert "collaborations" in article
            assert article["collaborations"] == collaboration
        else:
            assert "collaborations" not in article


def test_publication_info(parsed_articles):
    expected_results = (
        dict(
            journal_title="Journal of High Energy Physics",
            journal_year=2019,
            journal_volume="2019",
            journal_issue="1",
            journal_fpage="1",
            journal_lpage="29",
            journal_artid="JHEP012019210",
        ),
        dict(
            journal_title="European Physical Journal C",
            journal_year=2019,
            journal_volume="79",
            journal_issue="1",
            journal_fpage="1",
            journal_lpage="25",
            journal_artid="s10052-019-6572-3",
        ),
        dict(
            journal_title="European Physical Journal C",
            journal_year=2019,
            journal_volume="79",
            journal_issue="2",
            journal_fpage="1",
            journal_lpage="45",
            journal_artid="s10052-019-6540-y",
        ),
    )
    for expected, article in zip(expected_results, parsed_articles, strict=False):
        for k, v in expected.items():
            assert k in article
            assert article[k] == v


def test_page_nr(parsed_articles):
    expected_results = ([29], [25], [45])
    for expected, article in zip(expected_results, parsed_articles, strict=False):
        assert "page_nr" in article
        assert article["page_nr"] == expected


def test_copyrights(parsed_articles):
    expected_results = (
        {"copyright_holder": "SISSA, Trieste, Italy", "copyright_year": 2019},
        {"copyright_holder": "The Author(s)", "copyright_year": 2019},
        {
            "copyright_holder": "CERN for the benefit of the ATLAS collaboration",
            "copyright_year": 2019,
        },
    )
    for expected, article in zip(expected_results, parsed_articles, strict=False):
        for k, v in expected.items():
            assert k in article
            assert article[k] == v


def test_arxiv(parsed_articles):
    expected_results = (
        [dict(value="1811.06048")],
        [dict(value="1810.09837")],
        [dict(value="1807.07447v1")],
    )

    for expected, article in zip(expected_results, parsed_articles, strict=False):
        assert "arxiv_eprints" in article
        assert article["arxiv_eprints"] == expected


def test_doctype(parsed_articles):
    expected_results = (
        "article",
        "article",
        "article",
    )

    for expected, article in zip(expected_results, parsed_articles, strict=False):
        assert "journal_doctype" in article
        assert article["journal_doctype"] == expected


def test_abstract(parsed_articles):
    abstracts = (
        "It was known that quantum curves and super Chern-Simons matrix models correspond to each other. "
        "From the viewpoint of symmetry, the algebraic curve of genus one, called the del Pezzo curve, enjoys "
        "symmetry of the exceptional algebra, while the super Chern-Simons matrix model is described by the free "
        "energy of topological strings on the del Pezzo background with the symmetry broken. We study the symmetry "
        "breaking of the quantum cousin of the algebraic curve and reproduce the results in the super Chern-Simons matrix model.",
        "We discuss in detail the distributions of energy, radial pressure and tangential pressure inside the nucleon. "
        "In particular, this discussion is carried on in both the instant form and the front form of dynamics. Moreover "
        "we show for the first time how these mechanical concepts can be defined when the average nucleon momentum does "
        "not vanish. We express the conditions of hydrostatic equilibrium and stability in terms of these two and "
        "three-dimensional energy and pressure distributions. We briefly discuss the phenomenological relevance of our "
        "findings with a simple yet realistic model. In the light of this exhaustive mechanical description of the "
        "nucleon, we also present several possible connections between hadronic physics and compact stars, like e.g. "
        "the study of the equation of state for matter under extreme conditions and stability constraints.",
        "This paper describes a strategy for a general search used by the ATLAS Collaboration to find potential indications "
        "of new physics. Events are classified according to their final state into many event classes. For each event class "
        "an automated search algorithm tests whether the data are compatible with the Monte Carlo simulated expectation in s"
        "everal distributions sensitive to the effects of new physics. The significance of a deviation is quantified using "
        "pseudo-experiments. A data selection with a significant deviation defines a signal region for a dedicated follow-up "
        "analysis with an improved background expectation. The analysis of the data-derived signal regions on a new dataset "
        "allows a statistical interpretation without the large look-elsewhere effect. The sensitivity of the approach is "
        "discussed using Standard Model processes and benchmark signals of new physics. As an example, results are shown "
        "for 3.2 fb $$^{-1}$$ of proton–proton collision data at a centre-of-mass energy of 13 $$\\text {TeV}$$ collected with the ATLAS detector "
        "at the LHC in 2015, in which more than 700 event classes and more than $$10^5$$ regions have been analysed. No significant "
        "deviations are found and consequently no data-derived signal regions for a follow-up analysis have been defined.",
        "The detection of gravitational waves with ground-based laser interferometers has opened a new window to test and constrain"
        " General Relativity (GR) in the strong, dynamical, and non-linear regime. In this paper, we follow an agnostic approach and"
        " we study the quasi-normal modes of gravitational perturbations of Johannsen black holes under the assumptions of the validity"
        " of the Einstein Equations and of low values of the black hole spin parameter and deformation parameters. We find that the"
        " deformation parameter $$\\alpha _{13}$$ has a stronger impact on the quasi-normal modes than the other leading order deformation"
        " parameters ( $$\\alpha _{22}$$ , $$\\alpha _{52}$$ , and $$\\epsilon _{3}$$ ). We derive a fitting formula for the fundamental"
        " modes with $$l=2$$ and $$l=3$$ for the deformation parameter $$\\alpha _{13}$$ valid in the slow rotation approximation"
        " ( $$a_* < 0.4$$ ). Finally, we constrain $$\\alpha _{13}$$ from the event GW170104; within our analysis, we find that"
        " the data of GW170104 are consistent with the predictions of GR.",
        "It is shown how spin one vector matter fields can be coupled to a Yang–Mills theory. Such matter fields are defined as "
        "belonging to a representation $\\textit{R}$ of this Yang–Mills gauge algebra $$\\mathfrak {g}$$ . It is also required that"
        " these fields together with the original gauge fields be the gauge fields of an embedding total gauge algebra"
        " $$\\mathfrak {g}_{\\textrm{tot}}$$ . The existence of a physically consistent Yang–Mills action for the total algebra"
        " is finally required. These conditions are rather restrictive, as shown in some examples: non-trivial solutions may"
        " or may not exist depending on the choice of the original algebra $$\\mathfrak {g}$$ and of the representation $\\textit{R}$."
        " Some examples are shown, the case of the initial algebra $$\\mathfrak {g}$$ = $$\\mathfrak {u}(1)\\oplus \\mathfrak {su}(2)$$ "
        "being treated in more detail.",
        "We report measurements of the absolute branching fractions $$\\mathcal{B}\\left({B}_{s}^{0}\\to {D}_{s}^{\\pm }X\\right)$$ , "
        "$$\\mathcal{B}\\left({B}_{s}^{0}\\to {D}^{0}/{\\overline{D} }^{0}X\\right)$$ , and $$\\mathcal{B}\\left({B}_{s}^{0}\\to {D}^{\\pm "
        "}X\\right)$$ , where the latter is measured for the first time. The results are based on a 121.4 fb data sample collected "
        "at the Υ(10860) resonance by the Belle detector at the KEKB asymmetric-energy $\\textit{e}$ $\\textit{e}$ collider. We "
        "reconstruct one $${B}_{s}^{0}$$ meson in $${e}^{+}{e}^{-}\\to \\Upsilon\\left(10860\\right)\\to {B}_{s}^{*}{\\overline{B} }_{s}^{*}$$"
        " events and measure yields of $${D}_{s}^{+}$$ , $\\textit{D}$ , and $\\textit{D}$ mesons in the rest of the event. We obtain"
        " $$\\mathcal{B}\\left({B}_{s}^{0}\\to {D}_{s}^{\\pm }X\\right)=\\left(68.6\\pm 7.2\\pm 4.0\\right)\\%$$ , $$\\mathcal{B}\\le"
        "ft({B}_{s}^{0}\\to {D}^{0}/{\\overline{D} }^{0}X\\right)=\\left(21.5\\pm 6.1\\pm 1.8\\right)\\%$$ , and $$\\mathcal{B}\\le"
        "ft({B}_{s}^{0}\\to {D}^{\\pm }X\\right)=\\left(12.6\\pm 4.6\\pm 1.3\\right)\\%$$ , where the first uncertainty is statis"
        "tical and the second is systematic. Averaging with previous Belle measurements gives $$\\mathcal{B}\\left({B}_{s}"
        "^{0}\\to {D}_{s}^{\\pm }X\\right)=\\left(63.4\\pm 4.5\\pm 2.2\\right)\\%$$ and $$\\mathcal{B}\\left({B}_{s}^{0}\\to {D}^{0}/{"
        "\\overline{D} }^{0}X\\right)=\\left(23.9\\pm 4.1\\pm 1.8\\right)\\%$$ . For the $${B}_{s}^{0}$$ production fraction at the"
        " Υ(10860), we find $${f}_{s}=\\left({21.4}_{-1.7}^{+1.5}\\right)\\%$$ .",
        "The lepton flavor violating decays $$h\\rightarrow e_b^\\pm "
        "e_a^\\mp $$ , $$Z\\rightarrow e_b^\\pm e_a^\\mp $$ , and "
        "$$e_b\\rightarrow e_a \\gamma $$ will be discussed in the "
        "framework of the Two Higgs doublet model with presence of new "
        "inverse seesaw neutrinos and a singly charged Higgs boson that "
        "accommodate both $$1\\sigma $$ experimental data of $$(g-2)$$ "
        "anomalies of the muon and electron. Numerical results indicate "
        "that there exist regions of the parameter space supporting all "
        "experimental data of $$(g-2)_{e,\\mu }$$ as well as the "
        "promising LFV signals corresponding to the future experimental "
        "sensitivities.",
        None,
    )
    for abstract, article in zip(abstracts, parsed_articles, strict=False):
        if abstract is None:
            assert "abstract" not in article
        else:
            assert article["abstract"] == abstract


@pytest.fixture
def article_with_orcid(parser, datadir):
    with open(datadir / "s10052-024-12692-y.xml") as file:
        yield parser._generic_parsing(
            parser._publisher_specific_parsing(ET.fromstring(file.read()))
        )


def test_article_with_cleaned_orcid(article_with_orcid):
    expected_output = [
        {
            "surname": "Hong",
            "given_names": "T.",
            "email": "tthong@agu.edu.vn",
            "affiliations": [
                {
                    "value": "An Giang University, Long Xuyen, 880000, Vietnam",
                    "organization": "An Giang University",
                    "country": "Vietnam",
                    "ror": "https://ror.org/023pm6532",
                },
                {
                    "value": "Vietnam National University, Ho Chi Minh City, 700000, Vietnam",
                    "organization": "Vietnam National University",
                    "country": "Vietnam",
                },
            ],
            "full_name": "Hong, T.",
        },
        {
            "surname": "Tran",
            "given_names": "Q.",
            "email": "tqduyet@agu.edu.vn",
            "affiliations": [
                {
                    "value": "An Giang University, Long Xuyen, 880000, Vietnam",
                    "organization": "An Giang University",
                    "country": "Vietnam",
                    "ror": "https://ror.org/023pm6532",
                },
                {
                    "value": "Vietnam National University, Ho Chi Minh City, 700000, Vietnam",
                    "organization": "Vietnam National University",
                    "country": "Vietnam",
                },
            ],
            "full_name": "Tran, Q.",
        },
        {
            "surname": "Nguyen",
            "given_names": "T.",
            "email": "thanhphong@ctu.edu.vn",
            "affiliations": [
                {
                    "value": "Department of Physics, Can Tho University, 3/2 Street, Can Tho, Vietnam",
                    "organization": "Can Tho University",
                    "country": "Vietnam",
                    "ror": "https://ror.org/0071qz696",
                }
            ],
            "full_name": "Nguyen, T.",
        },
        {
            "surname": "Hue",
            "given_names": "L.",
            "email": "lethohue@vlu.edu.vn",
            "affiliations": [
                {
                    "value": "Subatomic Physics Research Group, Science and Technology Advanced Institute, Van Lang University, Ho Chi Minh City, Vietnam",
                    "organization": "Van Lang University",
                    "country": "Vietnam",
                    "ror": "https://ror.org/02ryrf141",
                }
            ],
            "full_name": "Hue, L.",
        },
        {
            "orcid": "0009-0005-5993-6895",
            "surname": "Nha",
            "given_names": "N.",
            "email": "nguyenhuathanhnha@vlu.edu.vn",
            "affiliations": [
                {
                    "value": "Subatomic Physics Research Group, Science and Technology Advanced Institute, Van Lang University, Ho Chi Minh City, Vietnam",
                    "organization": "Van Lang University",
                    "country": "Vietnam",
                    "ror": "https://ror.org/02ryrf141",
                },
                {
                    "value": "Faculty of Applied Technology, School of Technology, Van Lang University, Ho Chi Minh City, Vietnam",
                    "organization": "Van Lang University",
                    "country": "Vietnam",
                    "ror": "https://ror.org/02ryrf141",
                },
            ],
            "full_name": "Nha, N.",
        },
    ]

    assert expected_output == article_with_orcid["authors"]


@pytest.fixture
def article_with_no_affiliations(parser, datadir):
    with open(datadir / "country_issue.xml") as file:
        xml = process_xml(file.read())
        yield parser._generic_parsing(
            parser._publisher_specific_parsing(ET.fromstring(xml))
        )


def test_article_with_no_affiliations(article_with_no_affiliations):
    expected_output = [
        {
            "orcid": "0000-0001-7742-2998",
            "full_name": "Bettarini, S.",
            "surname": "Bettarini",
            "given_names": "S.",
        },
        {
            "orcid": "0000-0001-8857-8621",
            "full_name": "Bhardwaj, V.",
            "surname": "Bhardwaj",
            "given_names": "V.",
        },
        {
            "orcid": "0000-0001-6254-3594",
            "full_name": "Bhuyan, B.",
            "surname": "Bhuyan",
            "given_names": "B.",
        },
        {
            "orcid": "0000-0002-1524-6236",
            "full_name": "Bianchi, F.",
            "surname": "Bianchi",
            "given_names": "F.",
        },
        {
            "orcid": "0009-0003-0192-9073",
            "full_name": "Bierwirth, L.",
            "surname": "Bierwirth",
            "given_names": "L.",
        },
        {
            "orcid": "0000-0003-1449-6986",
            "full_name": "Bilka, T.",
            "surname": "Bilka",
            "given_names": "T.",
        },
        {
            "orcid": "0000-0002-7543-3471",
            "full_name": "Biswas, D.",
            "surname": "Biswas",
            "given_names": "D.",
        },
        {
            "orcid": "0000-0001-5735-8386",
            "full_name": "Bobrov, A.",
            "surname": "Bobrov",
            "given_names": "A.",
        },
    ]

    for d in expected_output:
        assert d in article_with_no_affiliations["authors"]


def test_pdf_data_availability_parsing(datadir):
    def file_to_bytesio(path: str) -> BytesIO:
        buffer = BytesIO()
        with open(path, "rb") as f:
            buffer.write(f.read())

        buffer.seek(0)
        return buffer

    pdf_1_filename = "data_and_code_available_1.pdf"
    pdf_1_path = path.join(datadir, pdf_1_filename)
    pdf_1_buffer = file_to_bytesio(pdf_1_path)
    pdf_1_expected = {
        "data_availability": {
            "statement": "My manuscript has no associated data. [Author's comment: Ancillary files with data of the figures are appended to the arXiv submission, arxiv:2503.09415 [physics.data-an].]",
            "urls": ["arxiv:2503.09415"],
        },
        "code_availability": {
            "statement": "This manuscript has associated code/ software in a data repository. [Author's comment: The code/software generated during and/or analysed during the current study is available in the smash-transport/sparkx Zenodo repository, https://zenodo.org/ records/15838371.]",
            "urls": ["https://zenodo.org/"],
        },
    }

    pdf_2_filename = "data_and_code_available_2.pdf"
    pdf_2_path = path.join(datadir, pdf_2_filename)
    pdf_2_buffer = file_to_bytesio(pdf_2_path)
    pdf_2_expected = {
        "data_availability": {
            "statement": "This manuscript has associated data in a data repository. [Authors' comment: The public release of data supporting the findings of this article will follow the CERN Open Data Policy [124]. Inquiries about plots and tables associated with this article can be addressed to atlas.publications@cern.ch.]",
        },
        "code_availability": {
            "statement": "This manuscript has associated code/software in a data repository. [Authors' comment: The ATLAS Collaboration's Athena software, including the configuration of the event generators, is open source (https://gitlab.cern.ch/atlas/athena).]",
            "urls": ["https://gitlab.cern.ch/atlas/athena).]"],
        },
    }

    pdf_3_filename = "no_data_and_code_available.pdf"
    pdf_3_path = path.join(datadir, pdf_3_filename)
    pdf_3_buffer = file_to_bytesio(pdf_3_path)
    pdf_3_expected = {
        "data_availability": {
            "statement": "This article has no associated data or the data will not be deposited.",
        },
        "code_availability": {
            "statement": "This article has no associated code or the code will not be deposited.",
        },
    }

    pdf_1_text = extract_text_from_pdf(pdf_1_buffer, pdf_1_filename)
    pdf_1_parsed = springer_parse_pdf(pdf_1_text)

    pdf_2_text = extract_text_from_pdf(pdf_2_buffer, pdf_2_filename)
    pdf_2_parsed = springer_parse_pdf(pdf_2_text)

    pdf_3_text = extract_text_from_pdf(pdf_3_buffer, pdf_3_filename)
    pdf_3_parsed = springer_parse_pdf(pdf_3_text)

    assert "data_availability" in pdf_1_parsed
    assert pdf_1_expected == pdf_1_parsed

    assert "data_availability" in pdf_2_parsed
    assert pdf_2_expected == pdf_2_parsed

    assert "data_availability" in pdf_3_parsed
    assert pdf_3_expected == pdf_3_parsed
