"""
HentaiFetcher Utils Module
==========================
工具函式模組
"""

from .helpers import (
    sanitize_filename,
    generate_eagle_id,
    natural_sort_key,
    create_progress_bar,
    format_comment_time,
    format_comments_for_annotation,
    find_images,
    get_first_image_as_cover,
)

from .url_parser import (
    parse_input_to_urls,
)

from .pdf_generator import (
    convert_images_to_pdf_batched,
    calculate_target_width,
)

__all__ = [
    'sanitize_filename',
    'generate_eagle_id',
    'natural_sort_key',
    'create_progress_bar',
    'format_comment_time',
    'format_comments_for_annotation',
    'find_images',
    'get_first_image_as_cover',
    'parse_input_to_urls',
    'convert_images_to_pdf_batched',
    'calculate_target_width',
]
