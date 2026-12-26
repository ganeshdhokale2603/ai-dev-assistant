import { Component, Input } from '@angular/core';
import { CommonModule } from '@angular/common';

import { MatCardModule } from '@angular/material/card';

@Component({
  selector: 'app-story-point-estimate',
  standalone: true,
  imports: [
    CommonModule,
    MatCardModule
  ],
  templateUrl: './story-point-estimate.component.html'
})
export class StoryPointEstimateComponent {

  @Input()
  estimate = '';
}