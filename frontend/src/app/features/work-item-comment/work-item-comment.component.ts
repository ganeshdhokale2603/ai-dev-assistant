import { Component, Input } from '@angular/core';
import { CommonModule } from '@angular/common';
import { MatCardModule } from '@angular/material/card';
import { MatButtonModule } from '@angular/material/button';

@Component({
  selector: 'app-work-item-comment',
  standalone: true,
  imports: [
    CommonModule,
    MatCardModule,
    MatButtonModule
  ],
  templateUrl: './work-item-comment.component.html',
  styleUrls: ['./work-item-comment.component.scss']
})
export class WorkItemCommentComponent {

  @Input()
  comment = '';

  copy(): void {

    navigator.clipboard.writeText(
      this.comment
    );
  }
}