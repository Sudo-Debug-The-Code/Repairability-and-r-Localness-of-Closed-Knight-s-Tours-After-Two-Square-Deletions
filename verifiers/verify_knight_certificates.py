import argparse
import sys
from functools import lru_cache
from itertools import combinations, product
from pathlib import Path


def color(square, width):
    row, col = divmod(square, width)
    return (row + col) % 2


@lru_cache(maxsize=128)
def neighbors(height, width):
    moves = ((1, 2), (1, -2), (-1, 2), (-1, -2),
             (2, 1), (2, -1), (-2, 1), (-2, -1))
    result = []
    for square in range(height * width):
        row, col = divmod(square, width)
        result.append({(row + dy) * width + col + dx for dy, dx in moves
                       if 0 <= row + dy < height and 0 <= col + dx < width})
    return result


@lru_cache(maxsize=128)
def corner_neighbors(height, width):
    corners = (0, width - 1, (height - 1) * width, height * width - 1)
    moves = neighbors(height, width)
    return {square: corner for corner in corners for square in moves[corner]}


def admissible(height, width, a, b):
    if not 0 <= a < b < height * width or color(a, width) == color(b, width):
        return False
    near = corner_neighbors(height, width)
    return (a not in near or near[a] == b) and (b not in near or near[b] == a)


def check_tour(height, width, tour, squares):
    if len(tour) != len(squares) or set(tour) != squares:
        raise ValueError('Tour does not visit the required squares exactly once')
    moves = neighbors(height, width)
    previous = tour[-1]
    for square in tour:
        if square not in moves[previous]:
            raise ValueError(f'Illegal knight move: {previous} to {square}')
        previous = square


def open_path(tour, first, last):
    start = tour.index(first)
    path = tour[start:] + tour[:start]
    if path[-1] == last:
        return path
    if path[1] == last:
        return path[:1] + path[:0:-1]
    raise ValueError(f'Tour is missing the edge {first}--{last}')


@lru_cache(maxsize=512)
def square_map(height, width, transpose=False, flip_rows=False, flip_cols=False):
    new_height, new_width = (width, height) if transpose else (height, width)
    forward = []
    inverse = [0] * (height * width)
    for square in range(height * width):
        row, col = divmod(square, width)
        if transpose:
            row, col = col, row
        if flip_rows:
            row = new_height - 1 - row
        if flip_cols:
            col = new_width - 1 - col
        other = row * new_width + col
        forward.append(other)
        inverse[other] = square
    return forward, inverse


@lru_cache(maxsize=256)
def column_map(height, width, first_col, local_width):
    return [row * width + first_col + col for row in range(height)
            for col in range(local_width)]


def place(tour, height, width, first_col, local_width):
    columns = column_map(height, width, first_col, local_width)
    return tuple(columns[square] for square in tour)


def join_intact(height, width, cut, left, right):
    left = place(left, height, width, 0, cut)
    right = place(right, height, width, cut, width - cut)
    return (open_path(left, cut - 1, 2 * width + cut - 2)
            + open_path(right, 3 * width + cut, width + cut + 1))


def find_cut(height, width, a, b):
    for transpose in (False, True):
        h, w = (width, height) if transpose else (height, width)
        forward, _ = square_map(height, width, transpose)
        first, second = sorted((forward[a], forward[b]), key=lambda square: square % w)
        row_a, col_a = divmod(first, w)
        row_b, col_b = divmod(second, w)
        step = 1 if w % 2 else 2
        for cut in range(6, w - 5, step):
            if min(row_a, h - 1 - row_a) < 3 and cut - 3 <= col_a <= cut + 2:
                continue
            if min(row_b, h - 1 - row_b) < 3 and cut - 3 <= col_b <= cut + 2:
                continue
            split = col_a < cut <= col_b
            flip_rows = split and color(first, w) == color(2 * w + cut - 1, w)
            if flip_rows and h % 2:
                continue
            flip_cols = col_a >= cut
            forward, inverse = square_map(height, width, transpose, flip_rows, flip_cols)
            p, q = sorted((forward[a], forward[b]), key=lambda square: square % w)
            if flip_cols:
                cut = w - cut
            return h, w, cut, p, q, inverse
    return None


class Certificates:
    def __init__(self):
        self.intact = {}
        self.strips = {}
        self.damaged = {}

    def read(self, path, mixed):
        counts = {'intact': 0, 'strip': 0, 'damaged': 0}
        section = None
        with path.open(encoding='utf-8') as file:
            for line_no, line in enumerate(file, 1):
                line = line.strip()
                if line.startswith('# section '):
                    section = line.split()[-1]
                    if section not in counts:
                        raise ValueError(f'{path.name}:{line_no}: unknown section {section}')
                elif line and not line.startswith('#'):
                    try:
                        header, sequence = line.split('|')
                        case = tuple(map(int, header.split()))
                        tour = tuple(map(int, sequence.split()))
                        self.check_record(section, case, tour, mixed)
                        counts[section] += 1
                    except (ValueError, KeyError) as error:
                        raise ValueError(f'{path.name}:{line_no}: {error}') from error

        expected = (18, 18, 17485) if mixed else (9, 0, 4526)
        if (counts['intact'], counts['strip'], counts['damaged']) != expected:
            raise ValueError(f'{path.name}: incorrect record counts {counts}')
        print(f'{path.name}: {counts["intact"]} intact, {counts["strip"]} strip, '
              f'{counts["damaged"]} damaged tours verified.', file=sys.stderr)

    def check_record(self, section, case, tour, mixed):
        height, width = case[:2]
        if not (6 <= height <= 28 and 6 <= width <= 28):
            raise ValueError(f'Unexpected dimensions: {case}')
        squares = set(range(height * width))
        if section == 'intact':
            if len(case) != 2 or max(case) > 11 or height * width % 2:
                raise ValueError(f'Unexpected intact board: {case}')
            if mixed != (height % 2 != width % 2):
                raise ValueError(f'Wrong parity: {case}')
            check_tour(height, width, tour, squares)
            open_path(tour, width + 1, 3 * width)
            records = self.intact
        elif section == 'strip':
            height, width, row = case
            if not mixed or width != 10 or height not in range(7, 24, 2) or row not in (1, 2):
                raise ValueError(f'Unexpected strip: {case}')
            squares = {y * width + x for y in range(height) for x in range(2, 8)}
            squares.update((1, 20, 8, 29, row * width + 1, row * width + 8))
            check_tour(height, width, tour, squares)
            open_path(tour, 1, 20)
            open_path(tour, 8, 29)
            records = self.strips
        elif section == 'damaged':
            height, width, a, b = case
            if height % 2 or not admissible(height, width, a, b):
                raise ValueError(f'Invalid deletion pair: {case}')
            if mixed and width not in range(7, 24, 2):
                raise ValueError(f'Unexpected mixed board: {case}')
            if not mixed and width not in range(height, 23, 2):
                raise ValueError(f'Unexpected even board: {case}')
            check_tour(height, width, tour, squares - {a, b})
            records = self.damaged
        else:
            raise ValueError('Missing section header')
        if case in records:
            raise ValueError(f'Duplicate case: {case}')
        records[case] = tour

    def prescribed(self, height, width):
        if (height, width) in self.intact:
            return self.intact[height, width]
        if width >= 12:
            cut = width - 6
            tour = join_intact(height, width, cut, self.prescribed(height, cut),
                               self.prescribed(height, 6))
        elif height >= 12:
            cut = height - 6
            top = self.prescribed(cut, width)
            forward, _ = square_map(cut, width, transpose=True)
            left = tuple(forward[square] for square in top)
            joined = join_intact(width, height, cut, left, self.prescribed(width, 6))
            _, inverse = square_map(height, width, transpose=True)
            tour = tuple(inverse[square] for square in joined)
        else:
            raise ValueError(f'Missing prescribed tour on {height} by {width}')
        check_tour(height, width, tour, set(range(height * width)))
        open_path(tour, width + 1, 3 * width)
        self.intact[height, width] = tour
        return tour

    @lru_cache(maxsize=2048)
    def construct(self, height, width, a, b):
        for transpose in (False, True):
            h, w = (width, height) if transpose else (height, width)
            if h % 2 or (w % 2 == 0 and h > w):
                continue
            for flip_rows, flip_cols in product((False, True), repeat=2):
                forward, inverse = square_map(height, width, transpose, flip_rows, flip_cols)
                p, q = sorted((forward[a], forward[b]))
                tour = self.damaged.get((h, w, p, q))
                if tour is not None:
                    return tuple(inverse[square] for square in tour)

        cut = find_cut(height, width, a, b)
        if cut is not None:
            h, w, column, p, q, inverse = cut
            tour = self.join_at_cut(h, w, column, p, q)
            return tuple(inverse[square] for square in tour)

        if height % 2 and height <= 23 and width >= 30:
            return self.join_strip(height, width, a, b)
        if width % 2 and width <= 23 and height >= 30:
            forward, inverse = square_map(height, width, transpose=True)
            tour = self.join_strip(width, height, forward[a], forward[b])
            return tuple(inverse[square] for square in tour)
        raise ValueError(f'Missing tour for {(height, width, a, b)}')

    def join_at_cut(self, height, width, cut, a, b):
        row_a, col_a = divmod(a, width)
        row_b, col_b = divmod(b, width)
        left_a = row_a * cut + col_a
        right_width = width - cut
        if col_b < cut:
            left = self.construct(height, cut, left_a, row_b * cut + col_b)
            return join_intact(height, width, cut, left, self.prescribed(height, right_width))

        left = self.construct(height, cut, left_a, 3 * cut - 1)
        right_b = row_b * right_width + col_b - cut
        right = self.construct(height, right_width, 2 * right_width, right_b)
        left = place(left, height, width, 0, cut)
        right = place(right, height, width, cut, right_width)
        left_path = open_path(left, cut - 1, width + cut - 3)
        right_path = open_path(right, cut, width + cut + 2)
        # Restore the two temporary deletions at row 2.
        return left_path + (2 * width + cut - 1,) + right_path + (2 * width + cut,)

    def join_strip(self, height, width, a, b):
        a, b = sorted((a, b), key=lambda square: square % width)
        if width < 30 or a % width >= 9 or b % width < width - 9:
            raise ValueError('The strip does not separate the two deletions')
        row = 2 if color(a, width) == color(width + 11, width) else 1
        right_width = width - 18
        left_a = a // width * 12 + a % width
        right_b = b // width * right_width + b % width - 18
        left = self.construct(height, 12, left_a, row * 12 + 11)
        right = self.construct(height, right_width, row * right_width, right_b)
        left = place(left, height, width, 0, 12)
        right = place(right, height, width, 18, right_width)
        middle = place(self.strips[height, 10, row], height, width, 10, 10)
        edges = {(11, 2 * width + 10): left, (18, 2 * width + 19): right}
        tour = []
        for first, last in zip(middle, middle[1:] + middle[:1]):
            tour.append(first)
            outer = edges.get((min(first, last), max(first, last)))
            if outer is not None:
                tour.extend(open_path(outer, first, last)[1:-1])
        return tuple(tour)


def verify_boards(certificates, mixed, emit):
    pairs = classes = boards = 0
    for height in range(6, 29 if mixed else 23, 2):
        widths = range(7, 24, 2) if mixed else range(height, 23, 2)
        for width in widths:
            boards += 1
            squares = set(range(height * width))
            images = [square_map(height, width, transpose, flip_rows, flip_cols)[0]
                      for transpose in ((False, True) if height == width else (False,))
                      for flip_rows, flip_cols in product((False, True), repeat=2)]
            covered = set()
            board_pairs = 0
            for a, b in combinations(range(height * width), 2):
                if not admissible(height, width, a, b):
                    continue
                board_pairs += 1
                if (a, b) in covered:
                    continue
                for image in images:
                    p, q = sorted((image[a], image[b]))
                    covered.add((p, q))
                tour = certificates.construct(height, width, a, b)
                check_tour(height, width, tour, squares - {a, b})
                classes += 1
                if emit:
                    print(height, width, a, b, '|', *tour)
            if len(covered) != board_pairs:
                raise ValueError(f'Incomplete symmetry coverage on {height} by {width}')
            pairs += board_pairs
    parity = 'Even by odd' if mixed else 'Even by even'
    print(f'{parity}: {boards} boards, {pairs} admissible pairs, '
          f'{classes} symmetry classes verified.', file=sys.stderr)


def main():
    parser = argparse.ArgumentParser(description='Verify closed knight tour certificates.')
    parser.add_argument('--certificates', type=Path, metavar='DIRECTORY')
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--tour', type=int, nargs=4, metavar=('H', 'W', 'A', 'B'))
    mode.add_argument('--emit-even', action='store_true')
    mode.add_argument('--emit-mixed', action='store_true')
    args = parser.parse_args()
    folder = args.certificates
    if folder is None:
        here = Path(__file__).resolve().parent
        folders = (here.parent / 'Certificates', here, Path.cwd() / 'Certificates', Path.cwd())
        for folder in folders:
            if (folder / 'Even_by_Even.txt').is_file() and (folder / 'Even_by_Odd.txt').is_file():
                break
        else:
            raise ValueError('Could not find both certificate files. Use --certificates DIRECTORY.')

    certificates = Certificates()
    certificates.read(folder / 'Even_by_Even.txt', mixed=False)
    certificates.read(folder / 'Even_by_Odd.txt', mixed=True)
    if args.tour:
        height, width, a, b = args.tour
        a, b = sorted((a, b))
        if min(height, width) < 6 or height * width % 2 or not admissible(height, width, a, b):
            raise ValueError(f'Invalid board or deletion pair: {args.tour}')
        tour = certificates.construct(height, width, a, b)
        check_tour(height, width, tour, set(range(height * width)) - {a, b})
        print(height, width, a, b, '|', *tour)
        return

    verify_boards(certificates, mixed=False, emit=args.emit_even)
    verify_boards(certificates, mixed=True, emit=args.emit_mixed)
    for height in range(7, 24, 2):
        for row in (3, 4):
            a, b = row * 30, row * 30 + 29
            tour = certificates.join_strip(height, 30, a, b)
            check_tour(height, 30, tour, set(range(height * 30)) - {a, b})
    print('All 18 strip constructions verified.', file=sys.stderr)


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError) as error:
        sys.exit(str(error))
