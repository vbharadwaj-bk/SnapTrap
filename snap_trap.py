import random
import pygame
import pymunk
import pymunk.pygame_util
from pymunk import Vec2d

class Simulator:
    def __init__(self, num_players):
        pygame.init()
        self.font= pygame.font.SysFont('Helvetica', 30)
        self.num_players = num_players
        self.width, self.height = 600, 600
        self.center = self.width / 2, self.height / 2
        self.screen = pygame.display.set_mode((self.width, self.height))
        self.clock = pygame.time.Clock()
        self.dt = 1.0 / 60

        # 0 = Not started, 1 = In progress, unsettled, 2 = In progress, settled, 3 = Finished
        self.first_turn = True
        self.game_state = 0
        self.scores = [0] * self.num_players
        self.current_player = 0

    def process_input(self, x, y):
        max_distance = 50
        info = self.space.point_query_nearest((x, y), max_distance, pymunk.ShapeFilter())
        if info is not None and isinstance(info.shape, pymunk.Circle) and self.game_state == 2:
            self.space.remove(info.shape, info.shape.body)
            self.balls.remove(info.shape)
            self.game_state = 1
            
            return True
        return False


    def render_and_collect_input(self):
        running = True
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                exit(1) 
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                exit(1)
            elif event.type == pygame.MOUSEBUTTONDOWN:
                mouse_pos = pymunk.pygame_util.get_mouse_pos(self.screen)
                if self.process_input(mouse_pos[0], mouse_pos[1]):
                    running = False

        self.screen.fill(pygame.Color("white"))
        self.space.debug_draw(self.draw_options)

        text = None
        if self.game_state == 0:
            text = "Initializing..."
        elif self.game_state == 1:
            text = "Settling..."
        elif self.game_state == 2:
            text = f"Player {self.current_player + 1}'s turn"
        else:
            text = "Game Over."
        text_surface = self.font.render(text, False, (0, 0, 0))
        self.screen.blit(text_surface, (10, 10))

        for player in range(self.num_players):
            text = f"P{player + 1}: {self.scores[player]}"
            text_surface = self.font.render(text, False, (0, 0, 0))
            self.screen.blit(text_surface, (10, 50 + player * 30))

        mouse_pos = pymunk.pygame_util.get_mouse_pos(self.screen)
        max_distance = 50
        info = self.space.point_query_nearest(mouse_pos, max_distance, pymunk.ShapeFilter())
        if info is not None and isinstance(info.shape, pymunk.Circle):
            r = info.shape.radius + 4
            p = pymunk.pygame_util.to_pygame(info.shape.body.position, self.screen)
            pygame.draw.circle(self.screen, pygame.Color("red"), p, int(r), 2)

        pygame.display.flip()
        self.clock.tick(100)
        pygame.display.set_caption("fps: " + str(self.clock.get_fps()))

        return running

    def setup_game(self, render=False):
        running = True

        self.space = pymunk.Space()
        self.space.gravity = Vec2d(0.0, 900.0)
        self.draw_options = pymunk.pygame_util.DrawOptions(self.screen)
        self.balls = []

        container_width = 200
        container_height = 500
        container_left = self.center[0] - container_width / 2
        container_right = self.center[0] + container_width / 2
        container_top = self.center[1] - container_height / 2
        container_bottom = self.center[1] + container_height / 2

        friction = 0.5

        static_lines = [
            pymunk.Segment(self.space.static_body, Vec2d(container_left, container_top), Vec2d(container_left, container_bottom), 1.0),
            pymunk.Segment(self.space.static_body, Vec2d(container_right, container_top), Vec2d(container_right, container_bottom), 1.0),
            pymunk.Segment(self.space.static_body, Vec2d(container_left, container_bottom), Vec2d(container_right, container_bottom), 1.0),
        ]
        self.space.add(*static_lines)

        for line in static_lines:
            line.friction = friction

        pegs = [10] * 18 + [15] * 18 + [20] * 18
        random.shuffle(pegs)

        max_ball_radius = 20
        ball_tick_spacing = 10
        ticks_to_next_addition = ball_tick_spacing
        current_ball = 0
        self.snapper = None 

        while running:
            if ticks_to_next_addition <= 0 and current_ball < len(pegs):
                radius = pegs[current_ball]
                body = pymunk.Body()
                x = random.randint(container_left + max_ball_radius, container_right - max_ball_radius)
                body.position = x, 20
                shape = pymunk.Circle(body, radius)
                shape.density = 10
                shape.friction = friction

                color = None
                if radius == 10:
                    color = "orange"
                elif radius == 15:
                    color = "blue"
                else:
                    color = "red"

                shape.color = pygame.Color(color)
                self.space.add(body, shape)
                self.balls.append(shape)
                current_ball += 1

                if current_ball == len(pegs):
                    ticks_to_next_addition = 40
                else:
                    ticks_to_next_addition = ball_tick_spacing

            ticks_to_next_addition -= 1

            if current_ball >= len(pegs) and not self.snapper and ticks_to_next_addition <= 0:
                # Add a rectangle that sits on top of the container
                rect_width, rect_height = container_width - 5, 20
                rect_x, rect_y = self.center[0] - rect_width / 2, container_top
                body = pymunk.Body(mass=10, moment=float('inf'))
                body.position = rect_x + rect_width / 2, rect_y + rect_height / 2
                shape = pymunk.Poly.create_box(body, (rect_width, rect_height))
                shape.color = pygame.Color("grey")
                self.space.add(body, shape)
                shape.friction = friction
                self.snapper = shape
                ticks_to_next_addition = 200
            
            if render:
                running = self.render_and_collect_input()                

            if current_ball >= len(pegs) and self.snapper and ticks_to_next_addition <= 0:
                running = False

            self.space.step(self.dt)

        self.game_state = 1
        self.current_snapper_y = self.snapper.body.position.y 

    def process_turn(self, render=False):
        running = True
        while running and self.game_state == 1:
            old_positions = [
                self.snapper.body.position 
            ]
            for i in range(100):
                if render:
                    running = self.render_and_collect_input()
                self.space.step(self.dt)
            
            new_positions = [
                self.snapper.body.position
            ]

            position_changed = [
                (abs(o[0] - n[0]) > 2 or abs(o[1] - n[1]) > 2)
                for o, n in zip(old_positions, new_positions)
            ]

            if not any(position_changed):
                self.game_state = 2
                new_snapper_y = self.snapper.body.position.y

                if self.first_turn:
                    self.current_snapper_y = new_snapper_y
                    self.first_turn = False
                else:
                    self.scores[self.current_player] += 1

                if not self.first_turn and new_snapper_y > self.current_snapper_y + 10:
                    self.current_snapper_y = new_snapper_y
                    self.current_player = (self.current_player + 1) % self.num_players

        if len(self.balls) == 0:
            self.game_state = 3

        if render:
            while running:
                running = self.render_and_collect_input()


if __name__ == "__main__":
    simulator = Simulator(num_players=2)
    simulator.setup_game(render=True)

    while True:
        simulator.process_turn(render=True)